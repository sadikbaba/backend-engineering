from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

# Replace `notes.models.Note` with your actual Note model import path if different
from notes.models import Note

User = get_user_model()


class NoteAndRolePermissionsTestCase(APITestCase):
    def setUp(self):
        self.password = "StrongPass123"

        # 1. Create role groups and attach Note model permissions
        self.viewer_group, _ = Group.objects.get_or_create(name="viewer")
        self.editor_group, _ = Group.objects.get_or_create(name="editor")
        self.admin_group, _ = Group.objects.get_or_create(name="admin")

        note_ct = ContentType.objects.get_for_model(Note)
        perms = {
            perm.codename: perm
            for perm in Permission.objects.filter(content_type=note_ct)
        }

        self.viewer_group.permissions.set([perms["view_note"]])
        self.editor_group.permissions.set(
            [
                perms["view_note"],
                perms["add_note"],
                perms["change_note"],
            ]
        )
        self.admin_group.permissions.set(list(perms.values()))

        # 2. Create users
        self.plain_user = User.objects.create_user(
            username="plain_user", password=self.password
        )
        self.viewer = User.objects.create_user(
            username="viewer_user", password=self.password
        )
        self.editor = User.objects.create_user(
            username="editor_user", password=self.password
        )
        self.owner = User.objects.create_user(
            username="owner_user", password=self.password
        )
        self.admin_user = User.objects.create_user(
            username="admin_user", password=self.password
        )
        self.superuser = User.objects.create_superuser(
            username="superuser_admin",
            email="super@example.com",
            password=self.password,
        )

        # Assign initial group roles
        self.viewer.groups.set([self.viewer_group])
        self.editor.groups.set([self.editor_group])
        self.owner.groups.set([self.editor_group])
        self.admin_user.groups.set([self.admin_group])

        # 3. Seed a note owned by `self.owner`
        self.owned_note = Note.objects.create(
            title="Owner Note",
            content="Initial content by owner.",
            owner=self.owner,
        )

    def _login(self, username: str) -> str:
        response = self.client.post(
            reverse("login"),
            data={"username": username, "password": self.password},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response.data["access"]

    def _auth_headers(self, token: str) -> dict[str, str]:
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    # -------------------------------------------------------------------------
    # Role Assignment & Removal Tests
    # -------------------------------------------------------------------------

    def test_admin_can_assign_and_remove_roles(self):
        token = self._login(self.admin_user.username)
        headers = self._auth_headers(token)

        assign_resp = self.client.post(
            reverse("assign-role"),
            data={"username": self.plain_user.username, "role": "editor"},
            format="json",
            **headers,
        )
        self.assertEqual(assign_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(self.plain_user.groups.filter(name="editor").exists())

        remove_resp = self.client.post(
            reverse("remove-role"),
            data={"username": self.plain_user.username, "role": "editor"},
            format="json",
            **headers,
        )
        self.assertEqual(remove_resp.status_code, status.HTTP_200_OK)
        self.assertFalse(self.plain_user.groups.filter(name="editor").exists())

    def test_non_admin_cannot_assign_roles(self):
        for user in (self.plain_user, self.viewer, self.editor):
            token = self._login(user.username)
            resp = self.client.post(
                reverse("assign-role"),
                data={"username": self.plain_user.username, "role": "admin"},
                format="json",
                **self._auth_headers(token),
            )
            self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_superuser_can_assign_role_without_admin_group(self):
        token = self._login(self.superuser.username)
        resp = self.client.post(
            reverse("assign-role"),
            data={"username": self.plain_user.username, "role": "viewer"},
            format="json",
            **self._auth_headers(token),
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(self.plain_user.groups.filter(name="viewer").exists())

    # -------------------------------------------------------------------------
    # Viewer Permission Tests
    # -------------------------------------------------------------------------

    def test_viewer_can_list_and_retrieve_notes_but_cannot_write(self):
        token = self._login(self.viewer.username)
        headers = self._auth_headers(token)

        list_resp = self.client.get(reverse("note-list"), **headers)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)

        detail_resp = self.client.get(
            reverse("note-detail", args=[self.owned_note.pk]), **headers
        )
        self.assertEqual(detail_resp.status_code, status.HTTP_200_OK)

        create_resp = self.client.post(
            reverse("note-list"),
            data={"title": "Blocked", "content": "Viewer cannot post"},
            format="json",
            **headers,
        )
        self.assertEqual(create_resp.status_code, status.HTTP_403_FORBIDDEN)

        delete_resp = self.client.delete(
            reverse("note-detail", args=[self.owned_note.pk]), **headers
        )
        self.assertEqual(delete_resp.status_code, status.HTTP_403_FORBIDDEN)

    # -------------------------------------------------------------------------
    # Editor & Owner Permission Tests
    # -------------------------------------------------------------------------

    def test_editor_can_create_note_and_becomes_owner(self):
        token = self._login(self.editor.username)
        resp = self.client.post(
            reverse("note-list"),
            data={"title": "Editor Note", "content": "Created by editor"},
            format="json",
            **self._auth_headers(token),
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

        created = Note.objects.get(pk=resp.data["id"])
        self.assertEqual(created.owner, self.editor)

    def test_owner_can_update_own_note(self):
        token = self._login(self.owner.username)
        resp = self.client.patch(
            reverse("note-detail", args=[self.owned_note.pk]),
            data={"title": "Updated Owner Note"},
            format="json",
            **self._auth_headers(token),
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.owned_note.refresh_from_db()
        self.assertEqual(self.owned_note.title, "Updated Owner Note")

    def test_editor_cannot_modify_another_users_note(self):
        token = self._login(self.editor.username)
        resp = self.client.patch(
            reverse("note-detail", args=[self.owned_note.pk]),
            data={"title": "Hijacked Title"},
            format="json",
            **self._auth_headers(token),
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    # -------------------------------------------------------------------------
    # Admin & Superuser Permission Tests
    # -------------------------------------------------------------------------

    def test_admin_can_update_and_delete_any_note(self):
        token = self._login(self.admin_user.username)
        headers = self._auth_headers(token)

        patch_resp = self.client.patch(
            reverse("note-detail", args=[self.owned_note.pk]),
            data={"content": "Edited by admin"},
            format="json",
            **headers,
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)

        delete_resp = self.client.delete(
            reverse("note-detail", args=[self.owned_note.pk]), **headers
        )
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Note.objects.filter(pk=self.owned_note.pk).exists())

    def test_superuser_has_full_access_without_admin_group(self):
        token = self._login(self.superuser.username)
        headers = self._auth_headers(token)

        create_resp = self.client.post(
            reverse("note-list"),
            data={"title": "Super Note", "content": "By superuser"},
            format="json",
            **headers,
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)

        delete_resp = self.client.delete(
            reverse("note-detail", args=[self.owned_note.pk]), **headers
        )
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)
