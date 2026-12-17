# Upgrading XNAT 1.9 to 1.10

XNAT 1.10 moves from Java 8 to Java 21 and needs newer versions of some plugins.
It still runs on Tomcat 9 and PostgreSQL 14. This collection can upgrade a
server running XNAT 1.9.3.x in place.

> [!WARNING] The first start of XNAT 1.10 changes the database, and there is no
> way back other than restoring a backup taken before the upgrade. Anything
> added or changed after the upgrade is lost if you roll back.

## Before you upgrade

1. **Pin the collection.** Use a released version of this collection in your
   `requirements.yml`, not `main`, so that the upgrade only happens when you
   choose.
2. **Install the OpenCV native library on 1.9 first** (on by default,
   `xnat_opencv_enabled`). XNAT 1.10.2 and later need it to decode compressed
   DICOM such as JPEG 2000; XNAT 1.9 ignores it.
3. **Check your plugins.** The default plugin list follows `xnat_version`
   (`xnat_plugin_urls_1_9` or `xnat_plugin_urls_1_10`). If you set
   `xnat_plugin_urls` or `xnat_server_specific_plugin_urls` yourself, use
   versions that support XNAT 1.10. Container Service 3.9.0 needs XNAT 1.10.1 or
   later; batch-launch 0.9.0 and OHIF 3.8.0 or later are the releases for 1.10.
   Remove stray dcm4che jars from `${xnat.home}/plugins`.
4. **Export Series Import Filters.** XNAT 1.10.1 removed them, and 1.10.3
   ignores any that are set, without a warning. Rewrite each one as a DicomEdit
   rule in the site or project anonymisation script, for example
   `(0008,103E) ~ "<regex>" ? reject[]`.
5. **PET/MR.** XNAT 1.10.1 removed the option to split PET/MR studies into
   separate PET and MR sessions: they now arrive as one PET/MR session.
6. **Pipeline engine and Automation.** Both are off by default for 1.10
   (`xnat_pipeline_engine_enabled`, `xnat_automation_enabled`). Session archive
   notification emails come from AutoRun, which needs the pipeline engine: to
   keep them, set `xnat_pipeline_engine_enabled: true`,
   `xnat_autorun_enabled: true` and add the pipeline engine plugin to
   `xnat_plugin_urls`.
7. **Customised templates.** If you override `Login.vm`, `Register.vm`,
   `DefaultTop.vm`, `RegisterExternalLogin.vm` or `PrearchiveDetails.vm`, merge
   in the changes from XNAT 1.10.2.
8. **Tell script owners.** Writes to data shared into a project return 403 and
   invalid searches return 422 (both already in 1.9.3.10). In 1.10.3, alias
   tokens of a disabled account stop working for good, even if the account is
   enabled again.
9. **Rehearse** on a copy of the server and its data, and time each step.

## Upgrade

Set in your inventory:

```yaml
xnat_version: 1.10.3
xnat_allow_major_upgrade: true # for this run only
```

`java_major_version` follows `xnat_version` (21 for 1.10) unless your inventory
sets it, in which case set it to 21.

If the `db` group has more than one host, also set `xnat_upgrade_db_dump_host`
for each XNAT server to the inventory host that runs its database. Otherwise the
role refuses the upgrade, because it cannot tell which database to dump.

Then run `install_xnat.yml`. The playbook:

1. reads the XNAT version deployed now and refuses to move to a new minor
   release unless `xnat_allow_major_upgrade` is true, before it changes anything
2. installs Java 21 (at least the minimum build in `java_minimum_versions`)
3. stops Tomcat and dumps the XNAT database on the database host to
   `xnat_upgrade_db_dump_dir` (`xnat_upgrade_db_dump: major`), after checking
   there is room
4. deploys the new WAR and plugins, clears Tomcat's compiled JSPs and starts
   XNAT, waiting up to `xnat_start_retries` × `xnat_start_delay` seconds for the
   database migration
5. checks XNAT reports the expected version

Remove `xnat_allow_major_upgrade` afterwards.

## Checks after the upgrade

- Log in; browse existing projects and sessions; upload a test session.
- Run a Container Service command.
- View a JPEG 2000 compressed session (OpenCV).
- Check `${xnat.home}/logs` for new errors.

## Roll back

1. Stop Tomcat.
2. Rename the upgraded database (keep it for diagnosis) and restore the dump:

   ```shell
   runuser -u postgres -- psql -c 'ALTER DATABASE xnat RENAME TO xnat_failed_upgrade'
   runuser -u postgres -- createdb -O xnat xnat
   runuser -u postgres -- pg_restore --exit-on-error -d xnat <dump>
   ```

3. Run `install_xnat.yml` with your previous settings and
   `xnat_allow_downgrade: true` (for this run only).

Sessions uploaded after the upgrade are not in the restored database, but their
files stay in the archive. New sessions reuse their accession numbers.
