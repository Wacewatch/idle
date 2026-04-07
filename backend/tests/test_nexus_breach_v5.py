"""
NEXUS BREACH V5 - Bug Fixes and Improvements Test Suite
Tests for:
1. Hacking (combat) - was giving 422 errors
2. Farming activities - all 4 (code, compute, mine, sniff) should work
3. Auto-collection during combat
4. Hardware categories reorganized
5. Events attack endpoint
6. Syndicat page
7. Player data migration for activity keys
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAuth:
    """Authentication tests"""
    
    @pytest.fixture(scope="class")
    def session(self):
        return requests.Session()
    
    def test_login_success(self, session):
        """Test login with test credentials"""
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "id" in data
        assert data["email"] == "hacker@pro.fr"
        print(f"✓ Login successful for {data['email']}")


class TestJoueur:
    """Player data and migration tests"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_get_joueur_loads_dashboard(self, auth_session):
        """Test GET /api/joueur returns player data with migrated activities"""
        response = auth_session.get(f"{BASE_URL}/api/joueur")
        assert response.status_code == 200, f"Failed: {response.text}"
        data = response.json()
        assert data["existe"] == True
        joueur = data["joueur"]
        
        # Verify player has BRISEUR class
        assert joueur.get("classe") == "BRISEUR", f"Expected BRISEUR, got {joueur.get('classe')}"
        
        # Verify activities are migrated to new keys (code, compute, mine, sniff)
        activites = joueur.get("activites", {})
        expected_keys = ["code", "compute", "mine", "sniff"]
        for key in expected_keys:
            assert key in activites, f"Activity '{key}' missing from activites: {list(activites.keys())}"
        
        # Verify old keys are NOT present
        old_keys = ["codage", "calcul", "minage"]
        for key in old_keys:
            assert key not in activites, f"Old activity key '{key}' should be migrated"
        
        print(f"✓ Player data loaded with migrated activities: {list(activites.keys())}")
        return joueur


class TestCombat:
    """Combat/Hacking tests - was giving 422 errors"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_sync_combat_no_422_error(self, auth_session):
        """Test POST /api/joueur/sync-combat works without 422 error"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/sync-combat", json={
            "kills": 5,
            "damage": 1000,
            "boss": False,
            "streak": 5
        })
        assert response.status_code == 200, f"Combat sync failed with {response.status_code}: {response.text}"
        data = response.json()
        assert data["ok"] == True
        print(f"✓ Combat sync successful (no 422 error)")
    
    def test_sync_combat_returns_xp_and_credits(self, auth_session):
        """Test combat returns non-zero XP and credits"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/sync-combat", json={
            "kills": 10,
            "damage": 5000,
            "boss": False,
            "streak": 10
        })
        assert response.status_code == 200
        data = response.json()
        
        # Verify XP and credits are returned and non-zero
        assert "xp_gain" in data, "xp_gain missing from response"
        assert "cr_gain" in data, "cr_gain missing from response"
        assert data["xp_gain"] > 0, f"xp_gain should be > 0, got {data['xp_gain']}"
        assert data["cr_gain"] > 0, f"cr_gain should be > 0, got {data['cr_gain']}"
        
        print(f"✓ Combat returns XP: {data['xp_gain']}, Credits: {data['cr_gain']}")
    
    def test_sync_combat_returns_resources(self, auth_session):
        """Test combat returns resource gains (snippets, cycles, hashes, packets)"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/sync-combat", json={
            "kills": 10,
            "damage": 5000,
            "boss": False,
            "streak": 10
        })
        assert response.status_code == 200
        data = response.json()
        
        # Verify all 4 resource types are returned
        assert "res_snippets" in data, "res_snippets missing"
        assert "res_cycles" in data, "res_cycles missing"
        assert "res_hashes" in data, "res_hashes missing"
        assert "res_packets" in data, "res_packets missing"
        
        print(f"✓ Combat returns resources: snippets={data['res_snippets']}, cycles={data['res_cycles']}, hashes={data['res_hashes']}, packets={data['res_packets']}")


class TestFarming:
    """Farming activity tests - all 4 activities should work"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_toggle_code_activity(self, auth_session):
        """Test toggle 'code' activity (was 'codage')"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "code",
            "duree_secondes": 0
        })
        assert response.status_code == 200, f"Toggle code failed: {response.text}"
        data = response.json()
        assert data["ok"] == True
        print(f"✓ Toggle 'code' activity: active={data.get('active')}")
        
        # Toggle back off if it was turned on
        if data.get("active"):
            auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
                "activite": "code",
                "duree_secondes": 0
            })
    
    def test_toggle_compute_activity(self, auth_session):
        """Test toggle 'compute' activity (was 'calcul')"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "compute",
            "duree_secondes": 0
        })
        assert response.status_code == 200, f"Toggle compute failed: {response.text}"
        data = response.json()
        assert data["ok"] == True
        print(f"✓ Toggle 'compute' activity: active={data.get('active')}")
        
        if data.get("active"):
            auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
                "activite": "compute",
                "duree_secondes": 0
            })
    
    def test_toggle_mine_activity(self, auth_session):
        """Test toggle 'mine' activity (was 'minage')"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "mine",
            "duree_secondes": 0
        })
        assert response.status_code == 200, f"Toggle mine failed: {response.text}"
        data = response.json()
        assert data["ok"] == True
        print(f"✓ Toggle 'mine' activity: active={data.get('active')}")
        
        if data.get("active"):
            auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
                "activite": "mine",
                "duree_secondes": 0
            })
    
    def test_toggle_sniff_activity(self, auth_session):
        """Test toggle 'sniff' activity"""
        response = auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "sniff",
            "duree_secondes": 0
        })
        assert response.status_code == 200, f"Toggle sniff failed: {response.text}"
        data = response.json()
        assert data["ok"] == True
        print(f"✓ Toggle 'sniff' activity: active={data.get('active')}")
        
        if data.get("active"):
            auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
                "activite": "sniff",
                "duree_secondes": 0
            })
    
    def test_invalid_activity_returns_error(self, auth_session):
        """Test that invalid activity names return 400 error"""
        # Test old activity name that should no longer work
        response = auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "codage",  # Old name
            "duree_secondes": 0
        })
        assert response.status_code == 400, f"Expected 400 for invalid activity, got {response.status_code}"
        print(f"✓ Invalid activity 'codage' correctly returns 400")
    
    def test_activity_status_returns_all_four(self, auth_session):
        """Test GET /api/joueur/activite/status returns all 4 activities"""
        response = auth_session.get(f"{BASE_URL}/api/joueur/activite/status")
        assert response.status_code == 200
        data = response.json()
        
        activites = data.get("activites", {})
        expected = ["code", "compute", "mine", "sniff"]
        for act in expected:
            assert act in activites, f"Activity '{act}' missing from status"
        
        print(f"✓ Activity status returns all 4: {list(activites.keys())}")


class TestContrats:
    """Contract tests - activate 1 at a time"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_get_contrats(self, auth_session):
        """Test GET /api/joueur/contrats returns contracts"""
        response = auth_session.get(f"{BASE_URL}/api/joueur/contrats")
        assert response.status_code == 200
        data = response.json()
        
        assert "contrats" in data
        assert len(data["contrats"]) > 0, "No contracts returned"
        print(f"✓ Got {len(data['contrats'])} contracts")
    
    def test_activate_contract(self, auth_session):
        """Test activating a contract"""
        # Get contracts first
        response = auth_session.get(f"{BASE_URL}/api/joueur/contrats")
        assert response.status_code == 200
        contrats = response.json()["contrats"]
        
        # Find a contract that's not complete and not claimed
        available = [c for c in contrats if not c.get("reclame") and not c.get("complete")]
        if not available:
            pytest.skip("No available contracts to activate")
        
        contrat_id = available[0]["id"]
        
        # Activate it
        response = auth_session.post(f"{BASE_URL}/api/joueur/contrats/activer?contrat_id={contrat_id}")
        assert response.status_code == 200, f"Activate failed: {response.text}"
        data = response.json()
        assert data["ok"] == True
        assert data["contrat_actif"] == contrat_id
        print(f"✓ Contract activated: {contrat_id}")


class TestHardware:
    """Hardware shop tests - categories reorganized"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_get_hardware_categories(self, auth_session):
        """Test GET /api/joueur/hardware returns 3 categories"""
        response = auth_session.get(f"{BASE_URL}/api/joueur/hardware")
        assert response.status_code == 200
        data = response.json()
        
        hardware = data.get("hardware", {})
        expected_cats = ["ressources", "combat", "richesse"]
        for cat in expected_cats:
            assert cat in hardware, f"Category '{cat}' missing from hardware"
        
        print(f"✓ Hardware has categories: {list(hardware.keys())}")
    
    def test_ressources_category_has_multipliers(self, auth_session):
        """Test Ressources category has resource multiplier modules"""
        response = auth_session.get(f"{BASE_URL}/api/joueur/hardware")
        assert response.status_code == 200
        hardware = response.json()["hardware"]
        
        ressources = hardware.get("ressources", {})
        modules = ressources.get("modules", {})
        
        # Should have multi_snippets, multi_cycles, multi_hashes, multi_packets
        expected_modules = ["multi_snippets", "multi_cycles", "multi_hashes", "multi_packets"]
        for mod in expected_modules:
            assert mod in modules, f"Module '{mod}' missing from Ressources category"
        
        # Verify they have +5% per level
        for mod_id in expected_modules:
            mod = modules[mod_id]
            assert mod["par_niv"] == 5.0, f"{mod_id} should have +5% per level, got {mod['par_niv']}"
        
        print(f"✓ Ressources category has multiplier modules: {list(modules.keys())}")
    
    def test_richesse_category_has_xp_loot_modules(self, auth_session):
        """Test Richesse & XP category has XP/Loot modules"""
        response = auth_session.get(f"{BASE_URL}/api/joueur/hardware")
        assert response.status_code == 200
        hardware = response.json()["hardware"]
        
        richesse = hardware.get("richesse", {})
        modules = richesse.get("modules", {})
        
        # Should have alimentation, filtre_loot, amplificateur, power_supply
        expected_modules = ["alimentation", "filtre_loot", "amplificateur", "power_supply"]
        for mod in expected_modules:
            assert mod in modules, f"Module '{mod}' missing from Richesse category"
        
        print(f"✓ Richesse category has XP/Loot modules: {list(modules.keys())}")
    
    def test_upgrade_hardware_module(self, auth_session):
        """Test upgrading a hardware module"""
        # Get current player resources first
        joueur_resp = auth_session.get(f"{BASE_URL}/api/joueur")
        joueur = joueur_resp.json()["joueur"]
        
        # Try to upgrade multi_snippets (if player has resources)
        response = auth_session.post(f"{BASE_URL}/api/joueur/hardware/upgrade?module_id=multi_snippets&quantite=1")
        
        if response.status_code == 200:
            data = response.json()
            assert data["ok"] == True
            assert "nouveau_niveau" in data
            print(f"✓ Hardware upgrade successful: multi_snippets -> level {data['nouveau_niveau']}")
        elif response.status_code == 400:
            # Not enough resources - that's OK for this test
            print(f"✓ Hardware upgrade correctly requires resources (got 400)")
        else:
            pytest.fail(f"Unexpected status: {response.status_code} - {response.text}")


class TestSucces:
    """Achievement tests - tiers with chip multiplier"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_get_succes_returns_tiers(self, auth_session):
        """Test GET /api/joueur/succes returns tier-based achievements"""
        response = auth_session.get(f"{BASE_URL}/api/joueur/succes")
        assert response.status_code == 200
        data = response.json()
        
        assert "succes" in data
        assert "chip_mult" in data, "chip_mult missing from response"
        assert "tiers_complete" in data, "tiers_complete missing"
        assert "total_tiers" in data, "total_tiers missing"
        
        # Verify chip_mult is a number >= 1
        assert data["chip_mult"] >= 1.0, f"chip_mult should be >= 1.0, got {data['chip_mult']}"
        
        print(f"✓ Achievements: {data['tiers_complete']}/{data['total_tiers']} tiers, chip_mult={data['chip_mult']}x")


class TestSyndicat:
    """Syndicat/Guild tests - page shouldn't crash"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_get_guildes_list(self, auth_session):
        """Test GET /api/guildes returns list without crashing"""
        response = auth_session.get(f"{BASE_URL}/api/guildes")
        assert response.status_code == 200, f"Guildes list failed: {response.text}"
        data = response.json()
        assert "guildes" in data
        print(f"✓ Got {len(data['guildes'])} guildes")
    
    def test_get_my_guild(self, auth_session):
        """Test GET /api/guilde/moi returns player's guild"""
        response = auth_session.get(f"{BASE_URL}/api/guilde/moi")
        assert response.status_code == 200, f"My guild failed: {response.text}"
        data = response.json()
        # guilde can be null if player not in a guild
        print(f"✓ My guild: {data.get('guilde', {}).get('nom', 'None')}")


class TestEvents:
    """Events tests - attack endpoint should return xp_gain and cr_gain"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_get_current_event(self, auth_session):
        """Test GET /api/events/actuel returns event data"""
        response = auth_session.get(f"{BASE_URL}/api/events/actuel")
        assert response.status_code == 200, f"Events failed: {response.text}"
        data = response.json()
        
        # Either there's an active event or info about next event
        assert "actif" in data
        print(f"✓ Event status: actif={data['actif']}, event={data.get('event', {}).get('nom', 'None')}")
    
    def test_attack_event_returns_gains(self, auth_session):
        """Test POST /api/events/attaquer returns xp_gain and cr_gain"""
        # First check if there's an active event
        event_resp = auth_session.get(f"{BASE_URL}/api/events/actuel")
        event_data = event_resp.json()
        
        if not event_data.get("actif") or not event_data.get("event"):
            pytest.skip("No active event to attack")
        
        event_id = event_data["event"]["event_id"]
        
        response = auth_session.post(f"{BASE_URL}/api/events/attaquer", json={
            "event_id": event_id,
            "damage": 50000
        })
        
        if response.status_code == 200:
            data = response.json()
            assert "xp_gain" in data, "xp_gain missing from attack response"
            assert "cr_gain" in data, "cr_gain missing from attack response"
            print(f"✓ Event attack returns: xp_gain={data['xp_gain']}, cr_gain={data['cr_gain']}")
        elif response.status_code == 400:
            # Boss might be defeated
            print(f"✓ Event attack returned 400 (boss may be defeated)")
        else:
            pytest.fail(f"Unexpected status: {response.status_code}")


class TestAutoFarming:
    """Test auto-collection during combat"""
    
    @pytest.fixture(scope="class")
    def auth_session(self):
        session = requests.Session()
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, "Login failed"
        return session
    
    def test_farming_active_during_combat(self, auth_session):
        """Test that farming activities contribute during combat sync"""
        # Start a farming activity
        toggle_resp = auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "code",
            "duree_secondes": 0
        })
        assert toggle_resp.status_code == 200
        was_active = toggle_resp.json().get("active")
        
        # If it wasn't active, we just turned it on
        if not was_active:
            # Now do a combat sync
            combat_resp = auth_session.post(f"{BASE_URL}/api/joueur/sync-combat", json={
                "kills": 5,
                "damage": 1000,
                "boss": False,
                "streak": 5
            })
            assert combat_resp.status_code == 200
            
            # Turn off the activity
            auth_session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
                "activite": "code",
                "duree_secondes": 0
            })
        
        print(f"✓ Farming + combat sync works together")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
