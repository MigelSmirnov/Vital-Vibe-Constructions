# PresuPro · публичный маршрут на VPS · 9 декабря 2026

Продолжение [серверной проверки 8 декабря](vps-validation-2026-12-08.md) и [передачи по Auth0](auth0-local-handoff-2026-12-08.md). На VPS запущен отдельный контейнер `presupro-public` из проверенного образа ревизии `cd4c7f45d422268c74476172a51bf28fc6708fc7`. Порт upstream опубликован на `127.0.0.1:8891`. Ключ привязки владельца и SQLite хранятся на VPS вне контейнера и каталога сайта. Для контейнера включён автоматический перезапуск.

## Auth0

С VPS получен [OIDC discovery](https://dev-ym5bxjl2x772n60l.eu.auth0.com/.well-known/openid-configuration). Поле `issuer` в точности равно `https://dev-ym5bxjl2x772n60l.eu.auth0.com/`. По адресу `jwks_uri` из discovery опубликованы два ключа RS256. Сертификат с [адреса текущего сертификата tenant](https://dev-ym5bxjl2x772n60l.eu.auth0.com/pem) сравнили в DER с полем `x5c[0]` обоих ключей. Совпал ровно один RSA-ключ с назначением `sig` и идентификатором `PNvg0ov2MvNf62I2pQYBB`. Из действующего сертификата извлекли публичный ключ и закрепили его в PresuPro. При ротации закреплённый ключ нужно обновить.

## Внешняя проверка HTTPS

До подключения оба пути возвращали 404. После локальной проверки upstream и успешного `caddy validate` Caddy перечитал конфигурацию с двумя точными путями. Резервная копия исходного файла на VPS — `~/presupro-public/Caddyfile.before`.

| Запрос к vitalvibeconstruction.com | Результат с внешней машины |
| --- | --- |
| POST /mcp без токена | 401. В заголовке WWW-Authenticate пришёл Bearer challenge с resource_metadata=https://vitalvibeconstruction.com/.well-known/oauth-protected-resource/mcp. |
| GET /.well-known/oauth-protected-resource/mcp | 200. В JSON поле resource равно https://vitalvibeconstruction.com/mcp, а authorization_servers содержит только https://dev-ym5bxjl2x772n60l.eu.auth0.com/ (с завершающим слешем). |
| GET / | 200. SHA-256 тела главной страницы совпал со значением до подключения. |

Вход из ChatGPT, проверка пользовательского токена и расчёт через публичный маршрут остаются непроверенными. Метаданные объявляют только `drafts:read`. Для создания сметы обработчик требует также `drafts:write`.
