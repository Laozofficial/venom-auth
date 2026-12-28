"""Tokens end when they say, whatever timezone the app is in, and belong to one kind of user."""

import datetime
import time
from zoneinfo import ZoneInfo

import pytest

from venomorm import DB, Model, Relation, Schema, useNow
from venomorm.casts import now

from venom_auth import Authenticatable, HasApiTokens, Passport, PersonalAccessToken, Sanctum, jwt
from tests.conftest import FakeRequest, User

# Hours away from most machines that run these tests, in both directions
ZONES = ["Pacific/Auckland", "Pacific/Honolulu"]


class Admin(Model, Authenticatable, HasApiTokens):
    table = "admins"
    guarded = []


@pytest.fixture(params=ZONES)
def zone(request):
    zone = ZoneInfo(request.param)
    useNow(lambda: datetime.datetime.now(zone))
    yield zone
    useNow(None)


@pytest.fixture
def tokenTables():
    with Schema.create("personal_access_tokens") as table:
        Sanctum.blueprint(table)
    with Schema.create("admins") as table:
        table.id()
        table.string("name")
        table.timestamps()


def bearer(manager, token, guard="api"):
    return manager.forRequest(FakeRequest(headers={"Authorization": f"Bearer {token}"})).guard(guard)


def test_a_sanctum_token_ends_at_the_moment_it_was_given(zone, manager, tokenTables):
    manager.config["guards"]["api"] = {"driver": "sanctum", "provider": "users"}
    user = User.create({"name": "Ada", "email": "ada@example.com"})
    utc = datetime.datetime.now(datetime.timezone.utc)
    hour = datetime.timedelta(hours=1)
    for moment in (utc, utc.astimezone(zone), utc.astimezone(zone).replace(tzinfo=None)):
        assert bearer(manager, user.createToken("later", expiresAt=moment + hour).plainTextToken).check()
        assert bearer(manager, user.createToken("over", expiresAt=moment - hour).plainTextToken).guest()


def test_the_guard_expiration_counts_from_when_the_token_was_made(zone, manager, tokenTables):
    manager.config["guards"]["api"] = {"driver": "sanctum", "provider": "users", "expiration": 30}
    issued = User.create({"name": "Ada", "email": "ada@example.com"}).createToken("phone")
    assert bearer(manager, issued.plainTextToken).check()
    old = (now() - datetime.timedelta(minutes=31)).strftime("%Y-%m-%d %H:%M:%S")
    DB.table("personal_access_tokens").update({"created_at": old})
    assert bearer(manager, issued.plainTextToken).guest()


def test_a_passport_refresh_token_lives_its_full_time(zone, manager):
    from venom_auth.passport import ClientRepository

    for name, blueprint in Passport.blueprints().items():
        with Schema.create(name) as table:
            blueprint(table)
    Passport.reset()
    Passport.useKey("test-key-" * 4)
    try:
        client, _secret = ClientRepository().create(None, "App", "https://app.test/callback")
        server = Passport.server()
        answer = server.issueTokens(client, 1, [])
        assert abs(jwt.unverified(answer["refresh_token"])["exp"] - time.time() - server.refreshTokensExpireIn * 60) < 5
    finally:
        Passport.reset()


def test_a_jwt_for_one_kind_of_user_is_refused_for_another(manager, tokenTables):
    manager.config["providers"]["admins"] = {"driver": "model", "model": Admin}
    manager.config["guards"]["api"] = {"driver": "jwt", "provider": "users", "secret": "shared"}
    manager.config["guards"]["phone"] = {"driver": "jwt", "provider": "users", "secret": "shared"}
    manager.config["guards"]["admin"] = {"driver": "jwt", "provider": "admins", "secret": "shared"}
    user = User.create({"name": "Ada", "email": "ada@example.com"})
    admin = Admin.create({"name": "Root"})
    assert user.id == admin.id
    token = bearer(manager, "x").fromUser(user)
    assert bearer(manager, token, "admin").guest()
    assert bearer(manager, token, "api").user().is_(user) and bearer(manager, token, "phone").user().is_(user)
    # A token made before 1.0 says nothing about its kind of user, and works until it ends
    older = jwt.encode({"sub": user.id, "exp": time.time() + 60}, "shared")
    assert bearer(manager, older).user().is_(user)


def test_sanctum_uses_the_morph_map(manager, tokenTables):
    manager.config["guards"]["api"] = {"driver": "sanctum", "provider": "users"}
    user = User.create({"name": "Ada", "email": "ada@example.com"})
    Relation.morphMap({"member": User})
    try:
        issued = user.createToken("phone")
        assert PersonalAccessToken.first().tokenable_type == "member"
        assert bearer(manager, issued.plainTextToken).check()
        # A token stored under the class name, before the map was honoured
        DB.table("personal_access_tokens").update({"tokenable_type": "User"})
        assert bearer(manager, issued.plainTextToken).check() and user.tokens().count() == 1
    finally:
        Relation.morphMap({}, merge=False)
