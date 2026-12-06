# Cloudflare Tunnel deployment

This guide prepares the synthetic demo for a private preview on a Netcup VPS.
The app's `user_id` selector is a fixture selector, not authentication. Keep the
public hostname protected by Cloudflare Access and enable **Protect with Access**
on the tunnel route. Use only synthetic fixtures until the application implements
real, verified user identity and authorization.

## Prerequisites

- Docker Engine with the Compose plugin on the VPS.
- A Cloudflare-managed `markovu.com` zone and permission to create a Tunnel route.
- An existing Cloudflare Access application for the chosen hostname, with an
  allow policy restricted to your account/team.
- A Cloudflare Tunnel token stored on the VPS outside the repository, with
  restrictive file permissions. Never commit or paste it into this project.

## 1. Build and start the app

Copy the repository to the VPS, then from the repository root:

```sh
docker compose build
docker compose up -d
docker compose ps
curl --fail http://127.0.0.1:8000/healthz
```

The host port binds to `127.0.0.1:8000`; it is not exposed on the VPS public
interfaces. The container runs as an unprivileged user with a read-only root
filesystem. This application does not need a database or persistent volume.

## 2. Create and protect the Tunnel route

In Cloudflare Zero Trust, create a Tunnel for the VPS and a **Published
application** route:

- Hostname: the chosen demo subdomain (for example `rag-demo.markovu.com`).
- Service: `http://app:8000` when using the included Compose `cloudflared`
  service; if the connector runs directly on the host, use
  `http://127.0.0.1:8000`.
- Create the Access application and allow policy before making the route public.
- Turn on **Protect with Access** for the tunnel route.

Store the tunnel token in a root-owned file on the VPS with mode `0600`, outside
the repository. Set `CLOUDFLARED_TOKEN_FILE` to that file's path and start the
connector with `docker compose --profile tunnel up -d`. Do not expose port 8000 or
publish the connector token in Git or chat. Tunnel setup and the Access policy
must be completed in Cloudflare's dashboard; this repository does not contain
account credentials or the token.

## Current security boundary

Cloudflare Access can restrict who reaches this demo, but the application still
accepts a user-selected fixture identity in each API request. This is acceptable
only for a clearly labelled synthetic preview behind Access. It is not suitable
for real contracts, multi-user production, or treating the selected fixture role
as a verified user permission. Before using real data, derive identity from a
verified token at the application, enforce authorization on every query and
citation request, add rate limits, and review logging and data-retention behavior.

## Local Compose run

The Compose file does not read the root `.env`; the default extractive demo
requires no secrets. Optional model-generation dependencies
are intentionally not installed in the production image. Avoid putting model API
keys in `.env` on the VPS unless that mode is deliberately implemented and reviewed.

```sh
docker compose up --build -d
docker compose logs --tail=100 app
docker compose down
```

## Update an existing VPS deployment

From the checkout used for the running Compose project, run
`bash deploy/update-demo.sh` as your SSH user. The script uses `sudo` for Docker
and requires Bash, `flock`, `curl`, and Docker Compose with `up --wait` support.
It updates a clean `main` checkout from GitHub and rebuilds only `app`. Success
requires the container health check and a host loopback check. Check the public
demo URL after deployment to confirm that the Cloudflare route serves it.

If an app container was running, its image is tagged
`permission-filtered-rag:rollback` before the build. For an app-only update,
you can restore that image using the same Compose project:

```sh
sudo docker image tag permission-filtered-rag:rollback permission-filtered-rag:local
sudo docker compose up -d --no-build --no-deps --force-recreate --wait app
```

This restores the image. If the deployment changed Compose settings, restore the
matching settings separately before recreating the container.

## Public demo search limits

The app allows 10 valid search submissions per client address in a 15-minute
window and handles up to two searches at once. The limit covers `POST /query`.
The example and citation endpoints remain available after the search quota is
used. Counters live in the single application process and reset on restart.
Shared IP addresses share a quota.

Before rolling out to public visitors, set `DEMO_TRUSTED_PROXIES` in a VPS
Compose project `.env` file (so it is available when deployment uses `sudo`) to the actual trusted reverse proxy peer address
(or addresses) as seen by Uvicorn. Configure the proxy chain to discard
client-supplied forwarding headers and forward the verified client address.
Keep the origin private and avoid wildcard trust. Without the proper proxy
configuration, visitors arriving through a shared proxy may share one quota.
Validate address attribution through the actual public route before advertising
this as a per-visitor allowance.
