# Installs a Redis server

Installs and starts the distribution's Redis server: `redis` on EL8 and EL9, and
`valkey` on EL10, where Valkey replaces Redis. Valkey is a fork of Redis that is
compatible with Redis clients.

The server uses the distribution's default configuration, which listens on
`127.0.0.1:6379` only. It is used by OMERO.web to store sessions (see
`omero_web_redis_enabled` in the [omero_web role](../omero_web/README.md)).

EL `8`, `9` and `10` are supported.

## Role Variables

`redis_server_name`: `valkey` on EL10 and later, `redis` otherwise.

`redis_package`: The package to install. Defaults to `redis_server_name`.

`redis_service`: The systemd service to enable and start. Defaults to
`redis_server_name`.

## Example Playbook

```yaml
- hosts: omero
  roles:
    - role: mirsg.infrastructure.redis
```
