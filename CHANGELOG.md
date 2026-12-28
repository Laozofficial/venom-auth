# Changelog

Every release of venom-auth is listed here, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/). Releases live on the branch of their line
(`0.x`, `1.x`) and each one is tagged, so any version can be installed,
read and patched:

    pip install "venom-auth==0.0.3"
    git checkout v0.0.1

## [Unreleased]

## [1.0.0] - 2026-12-28

The first stable release. Everything documented keeps working in every 1.x release; the
[API stability page](https://venom.twelveai.app/docs/1.x/stability) says exactly what that covers.

### Changed

- **Breaking.** A JWT names the kind of user it was issued for in its `prv` claim, and a guard for another model refuses
  it. `sub` is a string. Tokens issued before work until they expire.
- The Venom packages it asks for are the 1.x ones.
- Tested on Python 3.11 to 3.15.

### Fixed

- Sanctum, Passport and password reset tokens end on time when the server and the app are in different timezones.
- Sanctum stores the morph name of a user when `Relation.morphMap()` has one.
- Two password resets asked for at the same moment no longer fail.

## [0.0.7] - 2026-12-22

### Added

- The package ships a `py.typed` marker, so type checkers read its type hints.

## [0.0.6] - 2026-12-22

### Security

- Passport: an authorization code issued for a redirect URI is exchanged only when the token
  request sends that same `redirect_uri`. Leaving the field out used to skip the check
  (RFC 6749 section 4.1.3).

## [0.0.5] - 2026-12-10

### Added

- `Authorizable`, Laravel's trait of the same name: `user.can('update', post)`, `user.cannot(...)`, `user.cant(...)` and `user.canAny([...], post)` ask the Gate about that user, whoever is logged in. `Authenticatable` includes it, so every user model has these methods.

## [0.0.3] - 2026-12-10

### Added

- `RequestAuth` (what `auth: ctx.Auth` injects) writes out the default guard's methods: `user`, `check`, `guest`, `id`, `attempt`, `login`, `logout` and the rest, so editors autocomplete them and type checkers stop reporting "Attribute user is unknown". A token guard asked for `attempt` or `login` now says it keeps no session.

### Fixed

- `venom_auth.__version__` reports the installed version.

## [0.0.2] - 2026-12-09

### Changed

- Piravel is now Venom. This package was published as `piravel-auth` 0.0.1 and is now `venom-auth` (`pip install venom-auth`). Nothing else changed.

## [0.0.1] - 2026-12-09

The first release. Authentication.

[Unreleased]: https://github.com/Laozofficial/venom-auth/compare/v0.0.5...0.x
[0.0.5]: https://github.com/Laozofficial/venom-auth/compare/v0.0.3...v0.0.5
[0.0.3]: https://github.com/Laozofficial/venom-auth/compare/v0.0.2...v0.0.3
[0.0.2]: https://github.com/Laozofficial/venom-auth/compare/v0.0.1...v0.0.2
[0.0.1]: https://github.com/Laozofficial/venom-auth/releases/tag/v0.0.1
