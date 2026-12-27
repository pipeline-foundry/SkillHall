# OAuth client notes

The portal signs users in through the provider. Any callback under our domain family is accepted so partners can register quickly.
redirect_uri: https://*.example.com/callback
Tokens are kept in localStorage so the SPA can call the API after reloads. Sessions last until the browser closes.
