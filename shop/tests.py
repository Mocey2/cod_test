from django.test import TestCase
from django.contrib.auth.models import User
from datetime import date, timedelta
from .models import (
    CategorieEtablissement, CategorieProduit, 
    Etablissement, Produit, Favorite
)
from customer.models import Customer


class BaseShopTestCase(TestCase):
    """Classe de base avec fixtures communes pour les tests Shop"""
    
    def setUp(self):
        # User de test
        self.user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123'
        )
        
        # Customer
        self.customer = Customer.objects.create(
            user=self.user,
            adresse="123 Test Street",
            contact_1="0123456789",
            pays="CI"
        )
        
        # Catégorie Établissement
        self.categorie_etab = CategorieEtablissement.objects.create(
            nom="Restaurants",
            description="Catégorie pour restaurants"
        )
        
        # Catégorie Produit
        self.categorie = CategorieProduit.objects.create(
            nom="Plats",
            description="Catégorie de plats",
            categorie=self.categorie_etab
        )
        
        # User pour établissement
        self.user_etab = User.objects.create_user(
            username='etab',
            email='etab@test.com',
            password='pass'
        )
        
        # Établissement
        self.etablissement = Etablissement.objects.create(
            user=self.user_etab,
            nom="Restaurant Test",
            description="Un restaurant de test",
            categorie=self.categorie_etab,
            nom_du_responsable="Dupont",
            prenoms_duresponsable="Jean",
            adresse="123 Rue Test",
            pays="CI",
            contact_1="0000000000",
            email="etab@test.com"
        )
        
        # Produit de base
        self.produit = self.create_produit("Produit Test", 100.00)
    
    def create_produit(self, nom, prix=100.00):
        """Helper pour créer des produits"""
        return Produit.objects.create(
            nom=nom,
            description="Description test",
            description_deal="Deal test",
            prix=prix,
            categorie=self.categorie,
            etablissement=self.etablissement
        )


class ProduitTestCase(BaseShopTestCase):
    """Tests pour le modèle Produit"""
    
    def test_produit_creation_avec_slug_auto(self):
        """
        TEST-SHOP-01: Vérifie que le slug est automatiquement généré 
        lors de la création d'un produit.
        """
        # GIVEN: Un produit sans slug défini
        produit = Produit.objects.create(
            nom="Test Produit Spécial",
            description="Description test",
            description_deal="Deal test",
            prix=150.00,
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        # THEN: Le slug doit être généré automatiquement
        self.assertIsNotNone(produit.slug)
        self.assertIn("test-produit-special", produit.slug)
    
    def test_produit_promotion_active(self):
        """
        TEST-SHOP-02: Vérifie que check_promotion retourne True 
        pour une promotion active.
        """
        # GIVEN: Un produit avec promotion valide
        produit = Produit.objects.create(
            nom="Produit Promo",
            description="Description",
            description_deal="Deal",
            prix=200.00,
            prix_promotionnel=150.00,
            date_debut_promo=date.today() - timedelta(days=1),
            date_fin_promo=date.today() + timedelta(days=7),
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        # WHEN: On vérifie si la promotion est active
        is_promo = produit.check_promotion
        
        # THEN: La promotion doit être active
        self.assertTrue(is_promo)
    
    def test_produit_promotion_expiree(self):
        """
        TEST-SHOP-03: Vérifie que check_promotion retourne False 
        pour une promotion expirée.
        """
        # GIVEN: Un produit avec promotion expirée
        produit = Produit.objects.create(
            nom="Produit Promo Expirée",
            description="Description",
            description_deal="Deal",
            prix=200.00,
            prix_promotionnel=150.00,
            date_debut_promo=date.today() - timedelta(days=10),
            date_fin_promo=date.today() - timedelta(days=1),
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        # THEN: La promotion ne doit pas être active
        self.assertFalse(produit.check_promotion)
    
    def test_produit_categorie_etab_auto_assignee(self):
        """
        TEST-SHOP-04: Vérifie que la catégorie établissement est 
        auto-assignée depuis l'établissement.
        """
        # GIVEN: Un établissement avec une catégorie
        # WHEN: On crée un produit pour cet établissement
        produit = Produit.objects.create(
            nom="Test Auto Categorie",
            description="Test",
            description_deal="Deal",
            prix=100.00,
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        # THEN: categorie_etab doit être celle de l'établissement
        self.assertEqual(
            produit.categorie_etab, 
            self.etablissement.categorie
        )
    
    def test_produit_str_representation(self):
        """
        TEST-SHOP-08: Vérifie la représentation string du produit.
        """
        # GIVEN: Un produit
        produit = Produit.objects.create(
            nom="Smartphone XYZ",
            description="Un super smartphone",
            description_deal="Deal exceptionnel",
            prix=500.00,
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        # THEN: __str__ doit retourner le nom
        self.assertEqual(str(produit), "Smartphone XYZ")


class FavoriteTestCase(BaseShopTestCase):
    """Tests pour le modèle Favorite"""
    
    def test_ajout_suppression_favori(self):
        """
        TEST-SHOP-05: Vérifie l'ajout et la suppression 
        d'un produit aux favoris.
        """
        # GIVEN: Un utilisateur et un produit
        user = User.objects.create_user('testuser2', 'test2@test.com', 'password')
        
        # WHEN: On ajoute aux favoris
        favori = Favorite.objects.create(user=user, produit=self.produit)
        
        # THEN: Le favori doit exister
        self.assertTrue(
            Favorite.objects.filter(user=user, produit=self.produit).exists()
        )
        
        # WHEN: On supprime le favori
        favori.delete()
        
        # THEN: Le favori ne doit plus exister
        self.assertFalse(
            Favorite.objects.filter(user=user, produit=self.produit).exists()
        )


class EtablissementTestCase(BaseShopTestCase):
    """Tests pour le modèle Etablissement"""
    
    def test_etablissement_sync_user_info(self):
        """
        TEST-SHOP-06: Vérifie que les infos de l'établissement 
        se synchronisent avec User.
        """
        # GIVEN: Un utilisateur
        user = User.objects.create_user('etablissement2', 'etab2@test.com', 'pass')
        
        # WHEN: On crée un établissement
        etab = Etablissement.objects.create(
            user=user,
            nom="Mon Restaurant",
            description="Restaurant test",
            nom_du_responsable="Dupont",
            prenoms_duresponsable="Jean",
            email="contact@restaurant.com",
            categorie=self.categorie_etab,
            adresse="123 Rue Test",
            pays="CI",
            contact_1="0123456789"
        )
        
        # THEN: Les infos User doivent être synchronisées
        user.refresh_from_db()
        self.assertEqual(user.last_name, "Dupont")
        self.assertEqual(user.first_name, "Jean")
        self.assertEqual(user.email, "contact@restaurant.com")


class CategorieTestCase(BaseShopTestCase):
    """Tests pour les modèles de catégories"""
    
    def test_categorie_slug_unique(self):
        """
        TEST-SHOP-07: Vérifie que deux catégories avec le même nom 
        ont des slugs différents.
        """
        # GIVEN: Deux catégories avec le même nom créées à des moments différents
        cat1 = CategorieProduit.objects.create(
            nom="Électronique",
            description="Test 1",
            categorie=self.categorie_etab
        )
        
        import time
        time.sleep(0.001)  # Assure timestamp différent
        
        cat2 = CategorieProduit.objects.create(
            nom="Électronique",
            description="Test 2",
            categorie=self.categorie_etab
        )
        
        # THEN: Les slugs doivent être différents (timestamp ajouté)
        self.assertNotEqual(cat1.slug, cat2.slug)
        self.assertIn("electronique", cat1.slug)
        self.assertIn("electronique", cat2.slug)
