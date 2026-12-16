# Installs the OMERO thumbnail microservice

Installs Glencoe Software's
[omero-ms-thumbnail](https://github.com/glencoesoftware/omero-ms-thumbnail) and
runs it as the `omero-ms-thumbnail` systemd service. It serves the thumbnail and
birds-eye view requests that OMERO.web would otherwise render, so the webclient
loads thumbnail grids without going through Django.

The service reads OMERO.web sessions from Redis, so OMERO.web must store its
sessions in Redis (see `omero_web_redis_enabled` in the
[omero_web role](../omero_web/README.md)), and `omero_ms_thumbnail_redis_url`
must point at the same Redis database. It talks to OMERO.server over Ice and
needs no database or file access.

The role only installs the service. Send requests to it from nginx, for example
with the `install_omero` playbook's nginx template, which does this when
`omero_ms_thumbnail_enabled` is true.

Java 11 or later must already be installed. EL `9` and `10` are supported.

## Role Variables

`omero_ms_thumbnail_version`, `omero_ms_thumbnail_url` and
`omero_ms_thumbnail_checksum`: The release to install, where to download it
from, and its checksum. Update the checksum when changing the version.

`omero_ms_thumbnail_basedir`: Releases are unpacked here, defaults to
`/opt/omero/ms`.

`omero_ms_thumbnail_dir`: Symlink to the installed release, which the service
runs from.

`omero_ms_thumbnail_system_user`: The user the service runs as, defaults to
`omero-web`. The user must already exist.

`omero_ms_thumbnail_port`: The port the service listens on, defaults to `8082`
rather than the upstream `8080`, which clashes with other services. Don't open
it in the firewall; nginx proxies to it.

`omero_ms_thumbnail_omero_host`, `omero_ms_thumbnail_omero_port`: OMERO.server,
defaults to `localhost:4064`.

`omero_ms_thumbnail_redis_url`: The Redis database holding OMERO.web sessions,
defaults to `redis://127.0.0.1:6379/0`.

`omero_ms_thumbnail_session_cookie_name`: OMERO.web's session cookie, defaults
to `sessionid`.

`omero_ms_thumbnail_java_opts`: Extra JVM options, such as `-Xmx2g`.

`omero_ms_thumbnail_config`: The contents of `config.yaml`, built from the
variables above.

`omero_ms_thumbnail_config_extra`: Merged recursively into
`omero_ms_thumbnail_config`, to set options without replacing the whole file.

`omero_ms_thumbnail_selinux_manage`: When SELinux is enabled, label the port so
nginx can connect to it. Defaults to `true`.

## Example Playbook

```yaml
- hosts: omero
  roles:
    - role: mirsg.infrastructure.omero_ms_thumbnail
      vars:
        omero_ms_thumbnail_redis_url: "{{ omero_web_redis_url }}"
```
