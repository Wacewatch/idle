"""
NEXUS BREACH V3 - Comprehensive Backend API Tests
Tests for: Farming, Contracts, Achievements, Item Evolution, Guild Boosts
"""
import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://infinite-grind-rpg.preview.emergentagent.com')

# Test credentials
TEST_EMAIL = "hacker@pro.fr"
TEST_PASSWORD = "hack123"

class TestAuthAndJoueur:
    """Authentication and player endpoints"""
    
    @pytest.fixture(scope="class")
    def session(self):
        """Create a session with cookies"""
        return requests.Session()
    
    def test_login_success(self, session):
        """Test login with valid credentials"""
        response = session.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "id" in data
        assert "email" in data
        print(f"✓ Login successful: {data['email']}")
    
    def test_get_joueur(self, session):
        """Test getting player data"""
        # Login first
        session.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        
        response = session.get(f"{BASE_URL}/api/joueur")
        assert response.status_code == 200, f"Get joueur failed: {response.text}"
        data = response.json()
        assert data.get("existe") == True, "Player should exist"
        assert "joueur" in data
        joueur = data["joueur"]
        assert joueur.get("classe") == "BRISEUR", f"Expected BRISEUR class, got {joueur.get('classe')}"
        print(f"✓ Player data retrieved: {joueur.get('pseudo')} - Level {joueur.get('niveau')}")
        return joueur


class TestFarmingActivities:
    """Tests for farming activity endpoints (codage, calcul, minage, sniff)"""
    
    @pytest.fixture(scope="class")
    def session(self):
        """Create authenticated session"""
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        return s
    
    def test_activite_status(self, session):
        """Test getting farming activity status"""
        response = session.get(f"{BASE_URL}/api/joueur/activite/status")
        assert response.status_code == 200, f"Activity status failed: {response.text}"
        data = response.json()
        assert "activites" in data
        
        # Check all 4 activities exist
        activites = data["activites"]
        # Note: API returns French names as keys (codage, calcul, minage, sniff)
        expected_activities = ["codage", "calcul", "minage", "sniff"]
        for act in expected_activities:
            assert act in activites, f"Missing activity: {act}"
            assert "nom" in activites[act]
            assert "niveau" in activites[act]
            assert "active" in activites[act]
            assert "taux_par_min" in activites[act]
        
        print(f"✓ All 4 farming activities found: {list(activites.keys())}")
        return activites
    
    def test_activite_toggle_start(self, session):
        """Test starting a farming activity"""
        response = session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "code",
            "duree_secondes": 0
        })
        assert response.status_code == 200, f"Toggle start failed: {response.text}"
        data = response.json()
        assert data.get("ok") == True
        # Could be starting or stopping depending on current state
        print(f"✓ Activity toggle successful: active={data.get('active')}")
    
    def test_activite_toggle_stop_and_collect(self, session):
        """Test stopping activity and collecting resources"""
        # First start the activity
        session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "compute",
            "duree_secondes": 0
        })
        
        # Wait a moment
        time.sleep(1)
        
        # Stop and collect
        response = session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "compute",
            "duree_secondes": 0
        })
        assert response.status_code == 200, f"Toggle stop failed: {response.text}"
        data = response.json()
        assert data.get("ok") == True
        print(f"✓ Activity stop/collect: resources={data.get('ressources_gagnees', 0)}, xp={data.get('xp_gagnees', 0)}")
    
    def test_invalid_activite(self, session):
        """Test invalid activity name"""
        response = session.post(f"{BASE_URL}/api/joueur/activite/toggle", json={
            "activite": "invalid_activity",
            "duree_secondes": 0
        })
        assert response.status_code == 400, "Should reject invalid activity"
        print("✓ Invalid activity correctly rejected")


class TestContratsJournaliers:
    """Tests for daily contracts endpoints"""
    
    @pytest.fixture(scope="class")
    def session(self):
        """Create authenticated session"""
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        return s
    
    def test_get_contrats(self, session):
        """Test getting daily contracts"""
        response = session.get(f"{BASE_URL}/api/joueur/contrats")
        assert response.status_code == 200, f"Get contrats failed: {response.text}"
        data = response.json()
        assert "contrats" in data
        assert "date" in data
        
        contrats = data["contrats"]
        assert len(contrats) == 4, f"Expected 4 daily contracts, got {len(contrats)}"
        
        for c in contrats:
            assert "id" in c
            assert "type" in c
            assert "nom" in c
            assert "desc" in c
            assert "objectif" in c
            assert "progres" in c
            assert "difficulte" in c
            assert "recompenses" in c
            assert "complete" in c
            assert "reclame" in c
            
            # Check rewards structure
            assert "credits" in c["recompenses"]
            assert "chips" in c["recompenses"]
            assert "hackcoin" in c["recompenses"]
        
        print(f"✓ {len(contrats)} daily contracts found")
        for c in contrats:
            print(f"  - {c['nom']} ({c['difficulte']}): {c['progres']}/{c['objectif']}")
        return contrats
    
    def test_reclamer_contrat_not_complete(self, session):
        """Test claiming incomplete contract should fail"""
        # Get contracts first
        response = session.get(f"{BASE_URL}/api/joueur/contrats")
        contrats = response.json()["contrats"]
        
        # Find an incomplete contract
        incomplete = next((c for c in contrats if not c["complete"]), None)
        if incomplete:
            response = session.post(f"{BASE_URL}/api/joueur/contrats/reclamer?contrat_id={incomplete['id']}")
            assert response.status_code == 400, "Should reject claiming incomplete contract"
            print(f"✓ Incomplete contract claim correctly rejected")
        else:
            print("⚠ All contracts complete, skipping incomplete test")
    
    def test_reclamer_contrat_complete(self, session):
        """Test claiming completed contract"""
        response = session.get(f"{BASE_URL}/api/joueur/contrats")
        contrats = response.json()["contrats"]
        
        # Find a complete but not claimed contract
        claimable = next((c for c in contrats if c["complete"] and not c["reclame"]), None)
        if claimable:
            response = session.post(f"{BASE_URL}/api/joueur/contrats/reclamer?contrat_id={claimable['id']}")
            assert response.status_code == 200, f"Claim failed: {response.text}"
            data = response.json()
            assert data.get("ok") == True
            assert "recompenses" in data
            print(f"✓ Contract claimed: +{data['recompenses']['credits']} CR, +{data['recompenses']['chips']} Chips")
        else:
            print("⚠ No claimable contracts available")


class TestSucces:
    """Tests for achievements/succès endpoints"""
    
    @pytest.fixture(scope="class")
    def session(self):
        """Create authenticated session"""
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        return s
    
    def test_get_succes(self, session):
        """Test getting achievements"""
        response = session.get(f"{BASE_URL}/api/joueur/succes")
        assert response.status_code == 200, f"Get succes failed: {response.text}"
        data = response.json()
        assert "succes" in data
        
        succes = data["succes"]
        expected_categories = ["combat", "collecte", "equipement", "economie", "progression", "contrats"]
        
        for cat in expected_categories:
            assert cat in succes, f"Missing category: {cat}"
            assert "nom" in succes[cat]
            assert "succes" in succes[cat]
            
            for s in succes[cat]["succes"]:
                assert "id" in s
                assert "nom" in s
                assert "desc" in s
                assert "objectif" in s
                assert "progres" in s
                assert "complete" in s
        
        print(f"✓ All 6 achievement categories found: {list(succes.keys())}")
        
        # Count completed achievements
        total = 0
        completed = 0
        for cat_data in succes.values():
            for s in cat_data["succes"]:
                total += 1
                if s["complete"]:
                    completed += 1
        print(f"  Progress: {completed}/{total} achievements completed")
        return succes


class TestItemAmelioration:
    """Tests for item evolution/amélioration endpoint"""
    
    @pytest.fixture(scope="class")
    def session(self):
        """Create authenticated session"""
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        return s
    
    def test_ameliorer_item_no_item(self, session):
        """Test améliorer with invalid item ID"""
        response = session.post(f"{BASE_URL}/api/joueur/ameliorer", json={
            "item_id": "invalid_item_id_12345",
            "slots_verrouilles": []
        })
        assert response.status_code == 404, "Should return 404 for invalid item"
        print("✓ Invalid item ID correctly rejected")
    
    def test_ameliorer_item_valid(self, session):
        """Test améliorer with valid item from inventory"""
        # Get player inventory
        response = session.get(f"{BASE_URL}/api/joueur")
        joueur = response.json()["joueur"]
        inventaire = joueur.get("inventaire", [])
        
        if not inventaire:
            print("⚠ No items in inventory to test amélioration")
            return
        
        # Find an item that can be improved
        item = next((i for i in inventaire if i.get("ameliorations", 0) < i.get("amelio_max", 5)), None)
        if not item:
            print("⚠ No items available for amélioration")
            return
        
        # Check if player has enough resources
        credits = joueur.get("credits", 0)
        snippets = joueur.get("ressources", {}).get("snippets", 0)
        cycles = joueur.get("ressources", {}).get("cycles", 0)
        
        response = session.post(f"{BASE_URL}/api/joueur/ameliorer", json={
            "item_id": item["id"],
            "slots_verrouilles": []
        })
        
        if response.status_code == 400:
            # Likely insufficient resources
            print(f"⚠ Amélioration failed (likely insufficient resources): {response.json().get('detail')}")
        else:
            assert response.status_code == 200, f"Amélioration failed: {response.text}"
            data = response.json()
            assert data.get("ok") == True
            assert "reussite" in data
            assert "chance" in data
            assert "item" in data
            assert "cout" in data
            print(f"✓ Amélioration attempt: success={data['reussite']}, chance={data['chance']}%")


class TestGuildeBoosts:
    """Tests for guild boost purchase endpoint"""
    
    @pytest.fixture(scope="class")
    def session(self):
        """Create authenticated session"""
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        return s
    
    def test_acheter_boost_no_guild(self, session):
        """Test buying boost without being in a guild"""
        # First check if player is in a guild
        response = session.get(f"{BASE_URL}/api/guilde/moi")
        guilde = response.json().get("guilde")
        
        if guilde:
            print("⚠ Player is in a guild, skipping no-guild test")
            return
        
        response = session.post(f"{BASE_URL}/api/guilde/acheter-boost?boost_type=atk")
        assert response.status_code == 400, "Should reject boost purchase without guild"
        print("✓ Boost purchase without guild correctly rejected")
    
    def test_acheter_boost_invalid_type(self, session):
        """Test buying invalid boost type"""
        response = session.get(f"{BASE_URL}/api/guilde/moi")
        guilde = response.json().get("guilde")
        
        if not guilde:
            print("⚠ Player not in guild, skipping invalid boost type test")
            return
        
        response = session.post(f"{BASE_URL}/api/guilde/acheter-boost?boost_type=invalid_boost")
        # 400 for invalid type, 403 if not officer
        assert response.status_code in [400, 403], f"Should reject invalid boost type or non-officer, got {response.status_code}"
        print(f"✓ Invalid boost type/non-officer correctly rejected ({response.status_code})")
    
    def test_acheter_boost_valid(self, session):
        """Test buying valid boost (if in guild with treasury)"""
        response = session.get(f"{BASE_URL}/api/guilde/moi")
        guilde = response.json().get("guilde")
        
        if not guilde:
            print("⚠ Player not in guild, skipping boost purchase test")
            return
        
        tresorerie = guilde.get("tresorerie", 0)
        if tresorerie < 80000:
            print(f"⚠ Insufficient treasury ({tresorerie}), skipping boost purchase")
            return
        
        response = session.post(f"{BASE_URL}/api/guilde/acheter-boost?boost_type=atk")
        if response.status_code == 403:
            print("⚠ Not an officer, cannot purchase boost")
        elif response.status_code == 200:
            data = response.json()
            assert data.get("ok") == True
            print(f"✓ Boost purchased: ATK now +{data.get('nouveau_boost')}%")
        else:
            print(f"⚠ Boost purchase returned {response.status_code}: {response.text}")


class TestGameData:
    """Tests for game data endpoints"""
    
    def test_get_activites(self):
        """Test getting activities data"""
        response = requests.get(f"{BASE_URL}/api/jeu/activites")
        assert response.status_code == 200
        data = response.json()
        assert "activites" in data
        
        activites = data["activites"]
        expected = ["code", "compute", "mine", "sniff"]
        for act in expected:
            assert act in activites
            assert "name" in activites[act]
            assert "desc" in activites[act]
            assert "ressource" in activites[act]
            assert "base_rate" in activites[act]
        
        print(f"✓ Activities data: {list(activites.keys())}")
    
    def test_get_succes_data(self):
        """Test getting achievements data structure"""
        response = requests.get(f"{BASE_URL}/api/jeu/succes")
        assert response.status_code == 200
        data = response.json()
        assert "succes" in data
        
        succes = data["succes"]
        expected_cats = ["combat", "collecte", "equipement", "economie", "progression", "contrats"]
        for cat in expected_cats:
            assert cat in succes
        
        print(f"✓ Succès data structure: {list(succes.keys())}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
