import { test, expect } from '/opt/pw/node_modules/@playwright/test/index.mjs';

test('sessão rejeitada não libera contexto privado nem persiste a credencial', async ({ page }) => {
  const requests = [];
  await page.route('**/api/v1/**', async route => {
    requests.push(new URL(route.request().url()).pathname);
    await route.fulfill({ status: 401, json: { code: 'invalid_session' } });
  });
  await page.goto('/?demo=projects&gallery=1');
  await expect(page.getByRole('heading', { name: 'Acessar sua conta' })).toBeVisible();
  await page.getByRole('button', { name: 'Entrar', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('Informe seu usuário');
  await expect(page.getByLabel('Usuário', { exact: true })).toBeFocused();
  expect(requests).toEqual([]);
  await page.getByLabel('Usuário', { exact: true }).fill('viewer');
  await page.getByLabel('Senha', { exact: true }).fill('fixture-invalid-session');
  await page.getByRole('button', { name: 'Entrar', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('Usuário ou senha incorretos');
  await expect(page.getByLabel('Senha', { exact: true })).toHaveValue('');
  await expect(page.getByRole('navigation', { name: 'Contexto do projeto' })).toHaveCount(0);
  await expect(page.getByLabel('Projeto acessível')).toHaveCount(0);
  await expect(page.getByRole('navigation', { name: 'Navegação principal' })).toHaveCount(0);
  expect(requests).toEqual(['/api/v1/session']);
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);
});

test('identidade da API é texto; sair remove o acesso e recarregar exige sessão', async ({ page }) => {
  const identity = '<img src=x onerror="window.ecInjected=true">';
  let revoked = false;
  await page.route('**/api/v1/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path === '/api/v1/session' && route.request().method() === 'DELETE') {
      revoked = true;
      await route.fulfill({ json: {} });
    } else if (path === '/api/v1/session') {
      await route.fulfill({ json: { token: 'fixture-token', identity, expires: '2099-01-01T00:00:00Z' } });
    } else if (path === '/api/v1/projects') {
      await route.fulfill({ json: { projects: [] } });
    } else {
      throw new Error('Requisição inesperada: ' + path);
    }
  });
  await page.goto('/');
  await page.getByLabel('Usuário', { exact: true }).fill('viewer');
  await page.getByLabel('Senha', { exact: true }).fill('fixture-session');
  await page.getByRole('button', { name: 'Entrar', exact: true }).click();
  await expect(page.locator('.topbar-identity')).toHaveText(identity);
  await expect(page.locator('main img')).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Projetos', exact: true })).toBeFocused();
  await page.getByRole('button', { name: 'Opções do usuário' }).click();
  expect(await page.evaluate(() => window.ecInjected)).toBeUndefined();
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);
  await page.getByRole('button', { name: 'Revogar e sair' }).click();
  await expect(page.getByLabel('Usuário', { exact: true })).toBeVisible();
  expect(revoked).toBe(true);
  await page.reload();
  await expect(page.getByLabel('Usuário', { exact: true })).toBeVisible();
  await expect(page.getByRole('navigation', { name: 'Contexto do projeto' })).toHaveCount(0);
  await expect(page.getByLabel('Projeto acessível')).toHaveCount(0);
  await expect(page.getByRole('navigation', { name: 'Navegação principal' })).toHaveCount(0);
});

test('entrada pública preserva teclado, reflow e bloqueia submissão duplicada', async ({ page }) => {
  let release;
  const response = new Promise(resolve => { release = resolve; });
  let calls = 0;
  await page.route('**/api/v1/session', async route => {
    calls++;
    await response;
    await route.fulfill({ status: 401, json: { code: 'invalid_session' } });
  });
  await page.setViewportSize({ width: 320, height: 900 });
  await page.goto('/');
  await expect(page.getByLabel('Usuário', { exact: true })).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(page.getByRole('link', { name: 'Ir ao conteúdo' })).toBeFocused();
  await expect(page.getByRole('link', { name: 'Ir ao conteúdo' })).toBeInViewport();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('main')).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(page.getByLabel('Usuário', { exact: true })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(page.getByLabel('Senha', { exact: true })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Mostrar senha' })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Entrar', exact: true })).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await page.getByLabel('Usuário', { exact: true }).fill('viewer');
  await page.getByLabel('Senha', { exact: true }).fill('fixture');
  await page.keyboard.press('Enter');
  await expect(page.getByRole('status')).toContainText('Verificando');
  await expect(page.getByRole('button', { name: 'Entrando…' })).toBeDisabled();
  await page.locator('form').evaluate(form => { form.requestSubmit(); form.requestSubmit(); });
  expect(calls).toBe(1);
  release();
  await expect(page.getByRole('alert')).toContainText('Usuário ou senha incorretos');
  await expect(page.getByLabel('Senha', { exact: true })).toHaveValue('');
  await expect(page.getByLabel('Senha', { exact: true })).toBeFocused();
  for (const width of [320, 390, 768, 1024, 1440, 1920]) {
    await page.setViewportSize({ width, height: 900 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    await expect(page.getByRole('button', { name: 'Entrar', exact: true })).toBeInViewport();
  }
});


test('home agrupa projetos reais da API, recolhe áreas, pesquisa e mantém reflow', async ({ page }) => {
  await page.route('**/api/v1/**', async route => {
    const path = new URL(route.request().url()).pathname;
    await route.fulfill({ json: path === '/api/v1/projects' ? { projects: [
      { project: 'frontend', role: 'editor', published: 4, effective: 4, active: true },
      { project: 'legacy-service', role: 'viewer', published: 2, effective: 2, active: false },
    ] } : { token: 'fixture-token', identity: 'operador', expires: '2099-01-01T00:00:00Z' } });
  });
  await page.goto('/');
  await page.getByLabel('Usuário', { exact: true }).fill('operador');
  await page.getByLabel('Senha', { exact: true }).fill('fixture-session');
  await page.getByRole('button', { name: 'Entrar', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Projetos', exact: true })).toBeFocused();
  const active = page.getByRole('button', { name: /Projetos ativos/ });
  const inactive = page.getByRole('button', { name: /Projetos inativos/ });
  await expect(page.getByRole('button', { name: 'frontend', exact: true })).toBeVisible();
  await active.focus();
  await page.keyboard.press('Enter');
  await expect(active).toHaveAttribute('aria-expanded', 'false');
  await expect(page.getByRole('button', { name: 'frontend', exact: true })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'legacy-service', exact: true })).toBeVisible();
  await page.keyboard.press('Space');
  await expect(active).toHaveAttribute('aria-expanded', 'true');
  await inactive.click();
  await expect(page.getByRole('button', { name: 'legacy-service', exact: true })).toHaveCount(0);
  await page.getByLabel('Buscar projetos').fill('frontend');
  await expect(page.getByRole('button', { name: 'frontend', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Configurações', exact: true }).click();
  await page.getByRole('button', { name: 'Escuro', exact: true }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Configurações', exact: true })).toBeFocused();
  await expect(page.getByRole('region', { name: 'Preferências da interface' })).toHaveCount(0);
  for (const width of [320, 390, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    await expect(active).toBeInViewport();
    await expect(page.getByLabel('Buscar projetos')).toBeInViewport();
  }
  await page.setViewportSize({ width: 390, height: 900 });
  await page.getByRole('button', { name: 'Alternar navegação' }).click();
  await expect(page.getByRole('navigation', { name: 'Navegação principal' })).toBeVisible();
  await page.getByRole('link', { name: 'Projetos', exact: true }).click();
  await expect(page.getByRole('navigation', { name: 'Navegação principal' })).toBeHidden();
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);
});
