import unittest
from unittest.mock import patch

from app import app


class LoginRedirectTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_bezoeker_wordt_naar_login_gestuurd(self):
        for pad in ("/", "/home", "/room"):
            with self.subTest(pad=pad):
                response = self.client.get(pad)
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.location, "/login")

    def test_bezoeker_kan_geen_kamer_aanmaken(self):
        with patch("app.rooms", {}) as kamers:
            response = self.client.post(
                "/home", data={"naam": "Sam", "create": "1", "room_id": "TEST"}
            )
            self.assertEqual(response.location, "/login")
            self.assertFalse(kamers)

    def test_openbare_paginas_blijven_bereikbaar(self):
        for pad in ("/login", "/create_acount", "/doc"):
            with self.subTest(pad=pad):
                self.assertEqual(self.client.get(pad).status_code, 200)

    def test_formulieren_blijven_op_dezelfde_server(self):
        login = self.client.get("/", follow_redirects=True).data
        self.assertIn(b'action="/login"', login)
        self.assertIn(b'href="/create_acount"', login)
        registratie = self.client.get("/create_acount").data
        self.assertIn(b'action="/create_acount"', registratie)

    def test_ingelogde_gebruiker_kan_naar_een_kamer(self):
        with self.client.session_transaction() as sessie:
            sessie["naam"] = "Sam"
        self.assertEqual(self.client.get("/").location, "/home")
        self.assertEqual(self.client.get("/home").status_code, 200)
        self.assertEqual(self.client.get("/room").location, "/home")
        with patch("app.rooms", {}):
            response = self.client.post(
                "/home", data={"naam": "", "create": "1", "room_id": "TEST"}
            )
            self.assertEqual(response.location, "/room")
            self.assertEqual(self.client.get("/room").status_code, 200)
