"""
NEXUS BREACH V4 - Backend API Tests
Testing new features: Intrusion redesign, Contract system, Hardware Shop, Succès, Syndicate taxes
"""
import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://infinite-grind-rpg.preview.emergentagent.com').rstrip('/')

class TestAuth:
    """Authentication tests"""
    
    def test_login_success(self):
        """Test login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "id" in data
        assert data["email"] == "hacker@pro.fr"
        print(f"Login successful: {data['email']}")
        return response.cookies
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "wrong@email.com",
            "password": "wrongpass"
        })
        assert response.status_code == 401


class TestJoueur:
    """Player endpoint tests"""
    
    @pytest.fixture
    def auth_cookies(self):
        """Get authenticated session cookies"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        assert response.status_code == 200
        return response.cookies
    
    def test_get_joueur(self, auth_cookies):
        """Test getting player data"""
        response = requests.get(f"{BASE_URL}/api/joueur", cookies=auth_cookies)
        assert response.status_code == 200
        data = response.json()
        assert data["existe"] == True
        assert "joueur" in data
        joueur = data["joueur"]
        assert "niveau" in joueur
        assert "credits" in joueur
        assert "chips" in joueur
        assert "ressources" in joueur
        print(f"Player: {joueur.get('pseudo')} - Level {joueur.get('niveau')}")


class TestSyncCombat:
    """Combat sync tests - verifying resource gains"""
    
    @pytest.fixture
    def auth_cookies(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        return response.cookies
    
    def test_sync_combat_returns_resources(self, auth_cookies):
        """Test that sync-combat returns resource gains (res_snippets, res_cycles, res_hashes, res_packets)"""
        response = requests.post(f"{BASE_URL}/api/joueur/sync-combat", 
            json={"kills": 10, "damage": 1000, "boss": False, "streak": 10},
            cookies=auth_cookies)
        
        assert response.status_code == 200, f"Sync combat failed: {response.text}"
        data = response.json()
        
        # Verify resource gains are returned
        assert "res_snippets" in data, "res_snippets not in response"
        assert "res_cycles" in data, "res_cycles not in response"
        assert "res_hashes" in data, "res_hashes not in response"
        assert "res_packets" in data, "res_packets not in response"
        
        # Verify they are positive numbers
        assert data["res_snippets"] >= 0
        assert data["res_cycles"] >= 0
        assert data["res_hashes"] >= 0
        assert data["res_packets"] >= 0
        
        print(f"Resource gains: snippets={data['res_snippets']}, cycles={data['res_cycles']}, hashes={data['res_hashes']}, packets={data['res_packets']}")
        print(f"XP: {data.get('xp_gain')}, CR: {data.get('cr_gain')}, Chips: {data.get('chips_gain')}")


class TestContrats:
    """Contract system tests"""
    
    @pytest.fixture
    def auth_cookies(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        return response.cookies
    
    def test_get_contrats(self, auth_cookies):
        """Test getting daily contracts"""
        response = requests.get(f"{BASE_URL}/api/joueur/contrats", cookies=auth_cookies)
        assert response.status_code == 200
        data = response.json()
        
        assert "contrats" in data
        contrats = data["contrats"]
        
        # Should have 6 contracts
        assert len(contrats) == 6, f"Expected 6 contracts, got {len(contrats)}"
        
        # All contracts should be about intrusions (kills type)
        for c in contrats:
            assert c["type"] == "kills", f"Contract type should be 'kills', got {c['type']}"
            assert "objectif" in c
            assert "progres" in c
            assert "recompenses" in c
            print(f"Contract: {c['nom']} - {c['desc']} ({c['difficulte']})")
        
        # Check for bonus_clear
        assert "bonus_clear" in data
        print(f"Bonus clear: {data['bonus_clear']}")
    
    def test_activer_contrat(self, auth_cookies):
        """Test activating a contract (1 active at a time)"""
        # First get contracts
        response = requests.get(f"{BASE_URL}/api/joueur/contrats", cookies=auth_cookies)
        assert response.status_code == 200
        contrats = response.json()["contrats"]
        
        # Find a contract that's not claimed
        available = [c for c in contrats if not c.get("reclame")]
        if not available:
            pytest.skip("No available contracts to activate")
        
        contrat_id = available[0]["id"]
        
        # Activate the contract
        response = requests.post(f"{BASE_URL}/api/joueur/contrats/activer?contrat_id={contrat_id}", 
            cookies=auth_cookies)
        assert response.status_code == 200, f"Activate failed: {response.text}"
        data = response.json()
        
        assert data["ok"] == True
        assert data["contrat_actif"] == contrat_id
        print(f"Activated contract: {contrat_id}")


class TestHardware:
    """Hardware shop tests"""
    
    @pytest.fixture
    def auth_cookies(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        return response.cookies
    
    def test_get_hardware(self, auth_cookies):
        """Test getting hardware data"""
        response = requests.get(f"{BASE_URL}/api/joueur/hardware", cookies=auth_cookies)
        assert response.status_code == 200
        data = response.json()
        
        assert "hardware" in data
        hw = data["hardware"]
        
        # Should have 3 categories
        assert "ressources" in hw, "Missing 'ressources' category"
        assert "combat" in hw, "Missing 'combat' category"
        assert "richesse" in hw, "Missing 'richesse' category"
        
        # Check ressources category
        res_cat = hw["ressources"]
        assert res_cat["nom"] == "RESSOURCES"
        assert "modules" in res_cat
        
        # Check combat category
        combat_cat = hw["combat"]
        assert combat_cat["nom"] == "COMBAT"
        
        # Check richesse category
        richesse_cat = hw["richesse"]
        assert richesse_cat["nom"] == "RICHESSE & XP"
        
        print(f"Hardware categories: {list(hw.keys())}")
        for cat_id, cat in hw.items():
            print(f"  {cat['nom']}: {len(cat['modules'])} modules")
    
    def test_upgrade_hardware(self, auth_cookies):
        """Test upgrading a hardware module"""
        # First check if player has enough resources
        response = requests.get(f"{BASE_URL}/api/joueur", cookies=auth_cookies)
        joueur = response.json()["joueur"]
        
        # Try to upgrade alimentation module
        response = requests.post(f"{BASE_URL}/api/joueur/hardware/upgrade?module_id=alimentation&quantite=1",
            cookies=auth_cookies)
        
        # May fail due to insufficient resources, which is expected
        if response.status_code == 400:
            error = response.json().get("detail", "")
            print(f"Upgrade failed (expected if low resources): {error}")
            assert "Pas assez" in error or "insuffisant" in error.lower()
        else:
            assert response.status_code == 200
            data = response.json()
            assert data["ok"] == True
            print(f"Upgraded module to level {data['nouveau_niveau']}")


class TestSucces:
    """Achievement system tests"""
    
    @pytest.fixture
    def auth_cookies(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        return response.cookies
    
    def test_get_succes(self, auth_cookies):
        """Test getting achievements with tiers and chip multiplier"""
        response = requests.get(f"{BASE_URL}/api/joueur/succes", cookies=auth_cookies)
        assert response.status_code == 200
        data = response.json()
        
        # Check for required fields
        assert "succes" in data
        assert "total_succes" in data
        assert "total_tiers" in data
        assert "tiers_complete" in data
        assert "chip_mult" in data
        
        succes = data["succes"]
        
        # Should have 6 categories
        expected_cats = ["combat", "collecte", "equipement", "economie", "progression", "contrats"]
        for cat in expected_cats:
            assert cat in succes, f"Missing category: {cat}"
        
        # Check structure of achievements
        for cat_id, cat in succes.items():
            assert "nom" in cat
            assert "succes" in cat
            for s in cat["succes"]:
                assert "tiers" in s, f"Achievement {s['id']} missing tiers"
                assert "tier_actuel" in s
                assert "tier_max" in s
                assert "recompense_chips" in s
        
        print(f"Total achievements: {data['total_succes']}")
        print(f"Tiers complete: {data['tiers_complete']}/{data['total_tiers']}")
        print(f"Chip multiplier: {data['chip_mult']}x")


class TestSyndicat:
    """Guild/Syndicate tests"""
    
    @pytest.fixture
    def auth_cookies(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hacker@pro.fr",
            "password": "hack123"
        })
        return response.cookies
    
    def test_get_ma_guilde(self, auth_cookies):
        """Test getting player's guild"""
        response = requests.get(f"{BASE_URL}/api/guilde/moi", cookies=auth_cookies)
        assert response.status_code == 200
        data = response.json()
        
        if data.get("guilde"):
            guilde = data["guilde"]
            assert "nom" in guilde
            assert "taxes" in guilde
            assert "boosts" in guilde
            print(f"Guild: {guilde['nom']}")
            print(f"Taxes: {guilde['taxes']}")
            print(f"Boosts: {guilde['boosts']}")
        else:
            print("Player not in a guild")
    
    def test_configurer_taxes(self, auth_cookies):
        """Test configuring guild taxes (requires being guild leader)"""
        # First check if player is in a guild and is leader
        response = requests.get(f"{BASE_URL}/api/guilde/moi", cookies=auth_cookies)
        guilde = response.json().get("guilde")
        
        if not guilde:
            pytest.skip("Player not in a guild")
        
        # Try to configure taxes
        response = requests.post(
            f"{BASE_URL}/api/guilde/configurer-taxes?credits=5&xp=2&ressources=1",
            cookies=auth_cookies
        )
        
        if response.status_code == 403:
            print("Not guild leader - cannot configure taxes (expected)")
        elif response.status_code == 200:
            data = response.json()
            assert data["ok"] == True
            assert "taxes" in data
            print(f"Taxes configured: {data['taxes']}")
        else:
            print(f"Unexpected response: {response.status_code} - {response.text}")


class TestGameData:
    """Game data endpoint tests"""
    
    def test_get_classes(self):
        """Test getting game classes"""
        response = requests.get(f"{BASE_URL}/api/jeu/classes")
        assert response.status_code == 200
        data = response.json()
        assert "classes" in data
        assert len(data["classes"]) == 6
        print(f"Classes: {list(data['classes'].keys())}")
    
    def test_get_zones(self):
        """Test getting game zones"""
        response = requests.get(f"{BASE_URL}/api/jeu/zones")
        assert response.status_code == 200
        data = response.json()
        assert "zones" in data
        assert len(data["zones"]) == 8
        print(f"Zones: {[z['name'] for z in data['zones']]}")
    
    def test_get_hardware_data(self):
        """Test getting hardware module definitions"""
        response = requests.get(f"{BASE_URL}/api/jeu/hardware")
        assert response.status_code == 200
        data = response.json()
        assert "modules" in data
        print(f"Hardware module categories: {list(data['modules'].keys())}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
