use argon2::{Argon2, PasswordHash, PasswordHasher, PasswordVerifier, password_hash::SaltString};
use std::io::Read;

// Same work factor as stored credentials. The dummy hash has no account and
// prevents nonexistent logins from skipping the password derivation.
const DUMMY_HASH: &str = "$argon2id$v=19$m=19456,t=2,p=1$AAAAAAAAAAAAAAAAAAAAAA$AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";

/// Validates the password policy without trimming or changing its bytes.
#[must_use]
pub fn valid_password(password: &str) -> bool {
    password.chars().count() >= ec_contracts::PASSWORD_MIN_CHARS
        && password.len() <= ec_contracts::PASSWORD_MAX_BYTES
        && !password.contains(['\0', '\r', '\n'])
}

/// Hashes a password using Argon2id and a fresh OS-provided 128-bit salt.
///
/// # Errors
/// Returns a generic error for invalid input, entropy failure or hashing failure.
pub fn hash_password(password: &str) -> Result<String, &'static str> {
    if !valid_password(password) {
        return Err("password_policy");
    }
    let mut salt = [0; 16];
    std::fs::File::open("/dev/urandom")
        .and_then(|mut file| file.read_exact(&mut salt))
        .map_err(|_| "password_entropy")?;
    let salt = SaltString::encode_b64(&salt).map_err(|_| "password_salt")?;
    Argon2::default()
        .hash_password(password.as_bytes(), &salt)
        .map(|hash| hash.to_string())
        .map_err(|_| "password_hash")
}

/// Verifies a password and performs the same derivation for an absent account.
#[must_use]
pub fn verify_password(password: &str, encoded: Option<&str>) -> bool {
    let Ok(hash) = PasswordHash::new(encoded.unwrap_or(DUMMY_HASH)) else {
        return false;
    };
    let verified = Argon2::default()
        .verify_password(password.as_bytes(), &hash)
        .is_ok();
    encoded.is_some() && verified
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn policy_counts_characters_and_preserves_spaces() {
        assert!(!valid_password(&"a".repeat(14)));
        assert!(valid_password(&"é".repeat(15)));
        assert!(valid_password(
            &"a".repeat(ec_contracts::PASSWORD_MAX_BYTES)
        ));
        assert!(!valid_password(
            &"a".repeat(ec_contracts::PASSWORD_MAX_BYTES + 1)
        ));
        for value in ["a\0password-long", "a\npassword-long", "a\rpassword-long"] {
            assert!(!valid_password(value));
            assert_eq!(hash_password(value), Err("password_policy"));
        }
    }

    #[test]
    fn salted_argon2id_accepts_only_the_original_password() {
        let password = "  correct password  ";
        let first = hash_password(password).unwrap();
        let second = hash_password(password).unwrap();
        assert_ne!(first, second);
        assert!(first.starts_with("$argon2id$v=19$m=19456,t=2,p=1$"));
        assert!(verify_password(password, Some(&first)));
        assert!(!verify_password(password.trim(), Some(&first)));
        assert!(!verify_password(password, None));
        assert!(!verify_password(password, Some("invalid")));
        assert!(PasswordHash::new(DUMMY_HASH).is_ok());
    }
}
