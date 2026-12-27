# OAuth client review: portal web app (authorization code flow)

Exact redirect URI match: the single registered callback is compared byte-for-byte against the request redirect_uri; scheme, host, port, and path must match exactly.
PKCE: code_challenge with S256 is sent on every authorization request and verified at redemption.
State check: a state parameter is generated per request, bound to the browser session, and validated on callback before codes are exchanged.
Nonce: for OIDC sign-in, a nonce is bound to the ID token and validated on receipt.
Issuer and audience validation: exact issuer matching against the discovered issuer; ID token audience validated to this client; access token audience validated to the API.
Token storage rules: refresh token held only in a secure HttpOnly cookie; access token kept in memory; nothing sensitive in web storage.
Refresh rotation and revocation: refresh tokens rotate on every use, reuse revokes the chain, and logout revokes tokens server-side.
