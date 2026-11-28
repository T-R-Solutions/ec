use super::http::header;
use super::protocol::envelope;
use super::random;
use ec_contracts::Failure;
use postgres::{Client, Transaction};
use serde_json::{Value, json};
use std::io::Read;
use tiny_http::Request;

pub(super) fn login(request: &mut Request, client: &mut Client) -> Result<Value, Failure> {
    if header(request, "Content-Type")
        .split(';')
        .next()
        .is_none_or(|value| !value.trim().eq_ignore_ascii_case("application/json"))
    {
        return Err((415, "content_type"));
    }
    let mut bytes = Vec::new();
    request
        .as_reader()
        .take(ec_contracts::LOGIN_BODY_MAX_BYTES + 1)
        .read_to_end(&mut bytes)
        .map_err(|_| (400, "body"))?;
    if bytes.len() as u64 > ec_contracts::LOGIN_BODY_MAX_BYTES {
        return Err((413, "body_limit"));
    }
    let payload: Value = serde_json::from_slice(&bytes).map_err(|_| (400, "json"))?;
    let (login, password) = credentials(&payload)?;
    reserve_attempt(client, login)?;

    let db = |_| (500, "database");
    let mut tx = client.transaction().map_err(db)?;
    tx.batch_execute("SET LOCAL lock_timeout='5s'; SET LOCAL statement_timeout='10s'")
        .map_err(db)?;
    // Password reset takes an exclusive lock on this row, then revokes sessions.
    // Holding the shared lock through session creation closes the reset race.
    let row = tx
        .query_opt(
            "SELECT password_hash FROM password_credentials WHERE identity=$1 FOR SHARE",
            &[&login],
        )
        .map_err(db)?;
    let encoded = row.as_ref().map(|row| row.get::<_, String>(0));
    if !ec_server_access::verify_password(password, encoded.as_deref()) {
        return Err((401, "credentials"));
    }
    let token = random().map_err(|_| (500, "entropy"))?;
    let row = tx.query_one(
        "INSERT INTO sessions(hash,identity,expires) VALUES($1,$2,clock_timestamp()+make_interval(secs => $3)) RETURNING expires::text",
        &[&ec_contracts::hash(token.as_bytes()), &login, &f64::from(ec_contracts::SESSION_SECONDS)],
    ).map_err(db)?;
    let expires: String = row.get(0);
    tx.commit().map_err(db)?;
    Ok(json!({"token":token,"identity":login,"expires":expires}))
}

fn credentials(payload: &Value) -> Result<(&str, &str), Failure> {
    envelope(payload, &["login", "password"])?;
    let login = payload["login"].as_str().ok_or((400, "credentials"))?;
    let password = payload["password"].as_str().ok_or((400, "credentials"))?;
    if !ec_contracts::valid_name(login) || !ec_server_access::valid_password(password) {
        return Err((401, "credentials"));
    }
    Ok((login, password))
}

fn reserve_attempt(client: &mut Client, login: &str) -> Result<(), Failure> {
    let db = |_| (500, "database");
    let mut tx = client.transaction().map_err(db)?;
    tx.batch_execute("SET LOCAL lock_timeout='5s'; SET LOCAL statement_timeout='10s'")
        .map_err(db)?;
    let digest = ec_contracts::hash(login.as_bytes());
    let bucket = i16::from_str_radix(&digest[..2], 16).map_err(|_| (500, "login_bucket"))?;
    // Always reserve global first. Persist rejected attempts separately from the
    // authentication transaction, so rollback cannot bypass either limit.
    let global = reserve(&mut tx, -1, ec_contracts::LOGIN_ATTEMPTS_PER_MINUTE)?;
    let account = global
        && reserve(
            &mut tx,
            bucket,
            ec_contracts::LOGIN_BUCKET_ATTEMPTS_PER_MINUTE,
        )?;
    tx.commit().map_err(db)?;
    if account {
        Ok(())
    } else {
        Err((429, "login_rate_limit"))
    }
}

fn reserve(tx: &mut Transaction<'_>, bucket: i16, limit: i32) -> Result<bool, Failure> {
    tx.query_opt(
        "UPDATE login_limits SET attempts=CASE WHEN window_start<=clock_timestamp()-interval '60 seconds' THEN 1 ELSE attempts+1 END, window_start=CASE WHEN window_start<=clock_timestamp()-interval '60 seconds' THEN clock_timestamp() ELSE window_start END WHERE bucket=$1 AND (window_start<=clock_timestamp()-interval '60 seconds' OR attempts<$2) RETURNING bucket",
        &[&bucket, &limit],
    )
    .map(|row| row.is_some())
    .map_err(|_| (500, "database"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn credentials_reject_malformed_and_preserve_password_bytes() {
        let input = json!({"login":"alice", "password":"  correct password  "});
        assert_eq!(credentials(&input), Ok(("alice", "  correct password  ")));
        for input in [
            json!({"login":"alice", "password":"short"}),
            json!({"login":"../alice", "password":"a correct password"}),
            json!({"login":"alice", "password":"a correct password\n"}),
        ] {
            assert_eq!(credentials(&input), Err((401, "credentials")));
        }
        for input in [
            json!({"login":null,"password":"a correct password"}),
            json!({"login":"alice","password":false}),
        ] {
            assert_eq!(credentials(&input), Err((400, "credentials")));
        }
        assert_eq!(credentials(&json!({})), Err((400, "envelope")));
        assert_eq!(
            credentials(&json!({"login":"alice", "password":"a correct password", "role":"admin"})),
            Err((400, "envelope"))
        );
    }
}
