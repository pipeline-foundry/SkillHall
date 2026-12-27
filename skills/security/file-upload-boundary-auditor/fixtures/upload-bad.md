# File upload notes

Users upload photos from the dashboard. Files go into the shared storage folder, each under the name the user picked.
We check the file extension covers the types we expect, and oversized files are trimmed by the web server timeout.
Processing happens in the upload handler. Downloads reuse the same link the uploader was given.
