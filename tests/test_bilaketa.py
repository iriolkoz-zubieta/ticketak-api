"""E3 — Ticketen bilaketa: testak lehenago.

`client` fixture-a tests/conftest.py-tik dator.
"""


def ticket_sortu(client, **overrides):
    """Ticket bat sortu eta sortutako JSON-a itzuli."""
    data = {"title": "Ordainketa ez da egiten"}
    data.update(overrides)
    response = client.post("/tickets", json=data)
    assert response.status_code == 201, response.text
    return response.json()


def test_bilaketa_tituluan_egiten_du(client):
    client.post("/tickets", json={"title": "Ordainketa ez da egiten"})
    client.post("/tickets", json={"title": "Saioa hasteko errorea"})

    response = client.get("/tickets?q=ordainketa")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_deskribapenean_ere_egiten_du(client):
    ticket_sortu(client, title="Ordainketa ez da egiten", description="Txartelak ez dira onartzen")
    ticket_sortu(client, title="Saioa hasteko errorea", description="Pasahitza okerra da")

    response = client.get("/tickets", params={"q": "txartelak"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_emaitzarik_gabea(client):
    ticket_sortu(client, title="Ordainketa ez da egiten")

    response = client.get("/tickets", params={"q": "inbentarioa"})

    assert response.status_code == 200
    assert response.json() == []


def test_bilaketa_q_hutsa_dena_itzultzen_du(client):
    ticket_sortu(client, title="Ordainketa ez da egiten")
    ticket_sortu(client, title="Saioa hasteko errorea")

    response = client.get("/tickets", params={"q": ""})

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_bilaketa_q_zuriunez_soilik_dena_dena_itzultzen_du(client):
    ticket_sortu(client, title="Ordainketa ez da egiten")
    ticket_sortu(client, title="Saioa hasteko errorea")

    response = client.get("/tickets", params={"q": "     "})

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_bilaketa_zuriuneak_kentzen_ditu(client):
    ticket_sortu(client, title="Ordainketa ez da egiten")
    ticket_sortu(client, title="Saioa hasteko errorea")

    response = client.get("/tickets", params={"q": "   ordainketa  "})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_status_iragazkiarekin_konbinatzen_da(client):
    ticket_sortu(client, title="Ordainketa irekia", status="open")
    ticket_sortu(client, title="Ordainketa itxia", status="closed")
    ticket_sortu(client, title="Beste gai bat", status="open")

    response = client.get("/tickets", params={"q": "ordainketa", "status": "open"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa irekia"]


def test_bilaketa_priority_iragazkiarekin_konbinatzen_da(client):
    ticket_sortu(client, title="Ordainketa urgentea", priority="urgent")
    ticket_sortu(client, title="Ordainketa arrunta", priority="low")

    response = client.get("/tickets", params={"q": "ordainketa", "priority": "urgent"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa urgentea"]


def test_bilaketa_portzentua_literala_da(client):
    ticket_sortu(client, title="100% ordainketa")
    ticket_sortu(client, title="1000 ordainketa")

    response = client.get("/tickets", params={"q": "100%"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["100% ordainketa"]


def test_bilaketa_azpimarra_literala_da(client):
    ticket_sortu(client, title="ticket_a errorea")
    ticket_sortu(client, title="ticketXa errorea")

    response = client.get("/tickets", params={"q": "ticket_a"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["ticket_a errorea"]


def test_bilaketa_maiuskulak_minuskulak_bereizi_gabe(client):
    ticket_sortu(client, title="Ordainketa ez da egiten")

    response = client.get("/tickets", params={"q": "ORDAINKETA"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_azpikatea_da(client):
    ticket_sortu(client, title="Ordainketa berantiarra")

    response = client.get("/tickets", params={"q": "dainke"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa berantiarra"]


def test_bilaketa_assignee_eremuan_ez_du_bilatzen(client):
    ticket_sortu(client, title="Saioa hasteko errorea", assignee="ordainketa")

    response = client.get("/tickets", params={"q": "ordainketa"})

    assert response.status_code == 200
    assert response.json() == []


def test_bilaketa_id_goranzko_ordenan_itzultzen_du(client):
    ticket_sortu(client, title="Ordainketa hirugarrena")
    ticket_sortu(client, title="Beste gai bat")
    ticket_sortu(client, title="Ordainketa lehenengoa")

    response = client.get("/tickets", params={"q": "ordainketa"})

    assert response.status_code == 200
    emaitzak = response.json()
    assert [t["id"] for t in emaitzak] == sorted(t["id"] for t in emaitzak)
    assert [t["title"] for t in emaitzak] == [
        "Ordainketa hirugarrena",
        "Ordainketa lehenengoa",
    ]
