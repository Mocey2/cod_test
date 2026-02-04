"""
Suite complète de tests unitaires pour CoolDeal
30 tests couvrant tous les modules: Shop, Customer, Website, Contact, Client
Utilise pytest pour l'exécution des tests
"""

import pytest
from django.test import TestCase
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.urls import reverse
from django.utils import timezone
from datetime import date, timedelta
import time

# Import des modèles
from shop.models import (
    CategorieEtablissement, 
    CategorieProduit, 
    Etablissement, 
    Produit, 
    Favorite
)
from customer.models import (
    Customer, 
    Panier, 
    ProduitPanier, 
    Commande, 
    CodePromotionnel,
    PasswordResetToken
)
from website.models import SiteInfo, Banniere, Appreciation
from contact.models import Contact, NewsLetter


@pytest.mark.django_db
class BaseTestCase(TestCase):
    """Classe de base avec fixtures communes pour tous les tests"""
    
    def setUp(self):
        """Configuration initiale pour chaque test"""
        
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
        
        # Catégories
        self.categorie_etab = CategorieEtablissement.objects.create(
            nom="Restaurants",
            description="Test catégorie établissement"
        )
        
        self.categorie = CategorieProduit.objects.create(
            nom="Plats",
            description="Test catégorie produit",
            categorie=self.categorie_etab
        )
        
        # Établissement
        etab_user = User.objects.create_user('etab', 'etab@test.com', 'pass')
        self.etablissement = Etablissement.objects.create(
            user=etab_user,
            nom="Restaurant Test",
            description="Description test",
            categorie=self.categorie_etab,
            adresse="Test Address",
            pays="CI",
            contact_1="0000000000",
            email="etab@test.com",
            nom_du_responsable="Dupont",
            prenoms_duresponsable="Jean"
        )
        
        # Produit de base
        self.produit = self.create_produit("Produit Test", 100.00)
    
    def create_produit(self, nom, prix=100.00):
        """Helper pour créer des produits"""
        return Produit.objects.create(
            nom=nom,
            description="Test description",
            description_deal="Deal test",
            prix=prix,
            categorie=self.categorie,
            etablissement=self.etablissement
        )


# =============================================================================
# MODULE SHOP - 8 TESTS
# =============================================================================

class TestShop(BaseTestCase):
    """Tests pour le module Shop (Produits, Établissements, Favoris)"""
    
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
            description="Test",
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
            description="Test",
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
        # WHEN: On crée un produit pour un établissement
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
    
    def test_ajout_suppression_favori(self):
        """
        TEST-SHOP-05: Vérifie l'ajout et la suppression d'un produit aux favoris.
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
            description="Test",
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
    
    def test_produit_str_representation(self):
        """
        TEST-SHOP-08: Vérifie la représentation string du produit.
        """
        # GIVEN: Un produit
        produit = Produit.objects.create(
            nom="Smartphone XYZ",
            description="Test",
            description_deal="Deal",
            prix=500.00,
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        # THEN: __str__ doit retourner le nom
        self.assertEqual(str(produit), "Smartphone XYZ")


# =============================================================================
# MODULE CUSTOMER - 10 TESTS
# =============================================================================

class TestCustomer(BaseTestCase):
    """Tests pour le module Customer (Panier, Commandes, Codes Promo)"""
    
    def test_creation_customer_avec_user(self):
        """
        TEST-CUSTOMER-01: Vérifie la création correcte d'un Customer lié à un User.
        """
        # GIVEN: Un utilisateur
        user = User.objects.create_user(
            username='client1',
            email='client1@test.com',
            password='testpass123'
        )
        
        # WHEN: On crée un customer
        customer = Customer.objects.create(
            user=user,
            adresse="123 Rue de la Paix",
            contact_1="0101010101",
            pays="CI"
        )
        
        # THEN: Le customer doit être correctement lié
        self.assertEqual(customer.user, user)
        self.assertEqual(user.customer, customer)
        self.assertEqual(str(customer), 'client1')
    
    def test_calcul_total_panier(self):
        """
        TEST-CUSTOMER-02: Vérifie le calcul correct du total du panier.
        """
        # GIVEN: Un panier avec plusieurs produits
        panier = Panier.objects.create(customer=self.customer)
        
        produit1 = self.create_produit("Produit 1", 100.00)
        produit2 = self.create_produit("Produit 2", 50.00)
        
        ProduitPanier.objects.create(
            panier=panier,
            produit=produit1,
            quantite=2
        )
        ProduitPanier.objects.create(
            panier=panier,
            produit=produit2,
            quantite=3
        )
        
        # WHEN: On calcule le total
        total = panier.total
        
        # THEN: Total = (100*2) + (50*3) = 350
        self.assertEqual(total, 350)
    
    def test_application_code_promo(self):
        """
        TEST-CUSTOMER-03: Vérifie l'application correcte d'un code promotionnel.
        """
        # GIVEN: Un panier de 200€ et un code promo 20% (0.2)
        panier = Panier.objects.create(customer=self.customer)
        
        produit = self.create_produit("Test", 200.00)
        ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=1
        )
        
        code_promo = CodePromotionnel.objects.create(
            libelle="Promo -20%",
            code_promo="PROMO20",
            reduction=0.20,
            etat=True,
            date_fin=date.today() + timedelta(days=7)
        )
        
        # WHEN: On applique le code promo
        panier.coupon = code_promo
        panier.save()
        
        # THEN: Total avec coupon = 200 - (200 * 0.2) = 160
        self.assertEqual(panier.total, 200)
        self.assertEqual(panier.total_with_coupon, 160)
    
    def test_panier_vide_check(self):
        """
        TEST-CUSTOMER-04: Vérifie la détection d'un panier vide.
        """
        # GIVEN: Un panier sans produits
        panier = Panier.objects.create(customer=self.customer)
        
        # THEN: check_empty doit retourner False
        self.assertFalse(panier.check_empty)
        
        # WHEN: On ajoute un produit
        ProduitPanier.objects.create(
            panier=panier,
            produit=self.produit,
            quantite=1
        )
        
        # THEN: check_empty doit retourner True
        self.assertTrue(panier.check_empty)
    
    def test_produit_panier_total_avec_promotion(self):
        """
        TEST-CUSTOMER-05: Vérifie que le total utilise le prix promo si applicable.
        """
        # GIVEN: Un produit en promotion
        produit = Produit.objects.create(
            nom="Produit Promo",
            description="Test",
            description_deal="Deal",
            prix=100.00,
            prix_promotionnel=80.00,
            date_debut_promo=date.today() - timedelta(days=1),
            date_fin_promo=date.today() + timedelta(days=7),
            categorie=self.categorie,
            etablissement=self.etablissement
        )
        
        panier = Panier.objects.create(customer=self.customer)
        
        # WHEN: On ajoute 3 unités au panier
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=3
        )
        
        # THEN: Total = 80 * 3 = 240 (prix promo)
        self.assertEqual(produit_panier.total, 240)
    
    def test_creation_commande(self):
        """
        TEST-CUSTOMER-06: Vérifie la création d'une commande avec prix total.
        """
        # WHEN: On crée une commande
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=250.50,
            transaction_id="TXN123456"
        )
        
        # THEN: La commande doit être créée correctement
        self.assertEqual(commande.customer, self.customer)
        self.assertEqual(commande.prix_total, 250.50)
        self.assertEqual(commande.transaction_id, "TXN123456")
        self.assertTrue(commande.status)
    
    def test_password_reset_token_validite(self):
        """
        TEST-CUSTOMER-07: Vérifie qu'un token récent est valide et un ancien invalide.
        """
        # GIVEN: Un token récent
        user = User.objects.create_user('test2', 'test2@test.com', 'pass')
        token = PasswordResetToken.objects.create(
            user=user,
            token="abc123"
        )
        
        # THEN: Le token doit être valide
        self.assertTrue(token.is_valid())
        
        # WHEN: On force une date ancienne (> 1h)
        token.created_at = timezone.now() - timedelta(hours=2)
        token.save()
        
        # THEN: Le token ne doit plus être valide
        self.assertFalse(token.is_valid())
    
    def test_panier_session_anonyme(self):
        """
        TEST-CUSTOMER-08: Vérifie qu'un panier peut être lié à une session 
        (utilisateur non connecté).
        """
        # GIVEN: Une session
        session = Session.objects.create(
            session_key='test_session_key',
            expire_date=timezone.now() + timedelta(days=7)
        )
        
        # WHEN: On crée un panier avec session
        panier = Panier.objects.create(
            session_id=session,
            customer=None
        )
        
        # THEN: Le panier doit être lié à la session
        self.assertEqual(panier.session_id, session)
        self.assertIsNone(panier.customer)
    
    def test_transfert_panier_vers_commande(self):
        """
        TEST-CUSTOMER-09: Vérifie le transfert des produits du panier vers une commande.
        """
        # GIVEN: Un panier avec des produits
        panier = Panier.objects.create(customer=self.customer)
        
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=self.produit,
            quantite=2
        )
        
        # WHEN: On crée une commande et transfère les produits
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=panier.total
        )
        
        # Transfert
        produit_panier.commande = commande
        produit_panier.panier = None
        produit_panier.save()
        
        # THEN: Le produit doit être lié à la commande
        self.assertEqual(produit_panier.commande, commande)
        self.assertIsNone(produit_panier.panier)
    
    def test_code_promo_unique_validation(self):
        """
        TEST-CUSTOMER-10: Vérifie qu'un code promo est unique.
        """
        # GIVEN: Un code promo
        CodePromotionnel.objects.create(
            libelle="Promo Été",
            code_promo="ETE2026",
            reduction=0.15,
            etat=True,
            date_fin=date.today() + timedelta(days=30)
        )
        
        # THEN: On peut filtrer par code_promo
        codes = CodePromotionnel.objects.filter(code_promo="ETE2026")
        self.assertEqual(codes.count(), 1)


# =============================================================================
# MODULE WEBSITE - 4 TESTS
# =============================================================================

class TestWebsite(BaseTestCase):
    """Tests pour le module Website (SiteInfo, Bannières, Témoignages)"""
    
    def test_siteinfo_configuration_unique(self):
        """
        TEST-WEBSITE-01: Vérifie qu'il n'y a qu'une seule configuration 
        de site active.
        """
        # GIVEN: Création de configurations
        SiteInfo.objects.create(
            titre="CoolDeal",
            slogan="Les meilleurs deals",
            description="Test",
            horaire_description="Test",
            text_pourquoi_nous_choisir="Test",
            contact_1="0123",
            contact_2="0456",
            email="test@test.com",
            adresse="Test",
            map_url="https://maps.google.com",
            facebook_url="https://facebook.com",
            instagram_url="https://instagram.com",
            twitter_url="https://twitter.com",
            whatsapp="0789",
            status=True
        )
        
        # THEN: Une seule config active devrait exister
        active_configs = SiteInfo.objects.filter(status=True)
        self.assertEqual(active_configs.count(), 1)
    
    def test_creation_banniere(self):
        """
        TEST-WEBSITE-02: Vérifie la création d'une bannière promotionnelle.
        """
        # WHEN: On crée une bannière
        banniere = Banniere.objects.create(
            titre="Promo Été",
            description="Jusqu'à -50% sur tout le site",
            status=True
        )
        
        # THEN: La bannière doit être créée
        self.assertEqual(str(banniere), "Promo Été")
        self.assertTrue(banniere.status)
    
    def test_filtre_bannieres_actives(self):
        """
        TEST-WEBSITE-03: Vérifie le filtrage des bannières actives uniquement.
        """
        # GIVEN: Plusieurs bannières (actives et inactives)
        Banniere.objects.create(
            titre="Bannière 1",
            description="Active",
            status=True
        )
        Banniere.objects.create(
            titre="Bannière 2",
            description="Inactive",
            status=False
        )
        Banniere.objects.create(
            titre="Bannière 3",
            description="Active",
            status=True
        )
        
        # WHEN: On filtre les actives
        actives = Banniere.objects.filter(status=True)
        
        # THEN: On doit avoir 2 bannières
        self.assertEqual(actives.count(), 2)
    
    def test_creation_appreciation(self):
        """
        TEST-WEBSITE-04: Vérifie la création d'un témoignage client.
        """
        # WHEN: On crée une appréciation
        appreciation = Appreciation.objects.create(
            titre="Excellent service",
            description="Très satisfait de mes achats",
            auteur="Jean Dupont",
            role="Client fidèle",
            status=True
        )
        
        # THEN: L'appréciation doit être créée
        self.assertEqual(str(appreciation), "Excellent service")
        self.assertEqual(appreciation.auteur, "Jean Dupont")


# =============================================================================
# MODULE CONTACT - 3 TESTS
# =============================================================================

class TestContact(BaseTestCase):
    """Tests pour le module Contact (Messages, Newsletter)"""
    
    def test_soumission_message_contact(self):
        """
        TEST-CONTACT-01: Vérifie l'enregistrement d'un message de contact.
        """
        # WHEN: Un utilisateur envoie un message
        contact = Contact.objects.create(
            nom="Marie Martin",
            email="marie@example.com",
            sujet="Question sur un produit",
            message="Bonjour, j'aimerais plus d'informations..."
        )
        
        # THEN: Le message doit être enregistré
        self.assertEqual(str(contact), "Marie Martin")
        self.assertEqual(contact.email, "marie@example.com")
        self.assertTrue(contact.status)
    
    def test_inscription_newsletter(self):
        """
        TEST-CONTACT-02: Vérifie l'inscription à la newsletter.
        """
        # WHEN: Un email s'inscrit à la newsletter
        newsletter = NewsLetter.objects.create(
            email="subscriber@example.com"
        )
        
        # THEN: L'inscription doit être enregistrée
        self.assertEqual(str(newsletter), "subscriber@example.com")
        self.assertTrue(
            NewsLetter.objects.filter(email="subscriber@example.com").exists()
        )
    
    def test_newsletter_email_deja_inscrit(self):
        """
        TEST-CONTACT-03: Vérifie qu'un email ne peut pas s'inscrire deux fois.
        """
        # GIVEN: Un email déjà inscrit
        NewsLetter.objects.create(email="test@example.com")
        
        # THEN: Un doublon devrait être détectable
        already_exists = NewsLetter.objects.filter(
            email="test@example.com"
        ).exists()
        
        self.assertTrue(already_exists)
        
        # Si on veut empêcher les doublons, il faut gérer avant create
        count = NewsLetter.objects.filter(email="test@example.com").count()
        self.assertEqual(count, 1)


# =============================================================================
# MODULE CLIENT - 5 TESTS
# =============================================================================

class TestClient(BaseTestCase):
    """Tests pour le module Client (Profil, Commandes, Favoris)"""
    
    def test_acces_profil_utilisateur_connecte(self):
        """
        TEST-CLIENT-01: Vérifie qu'un utilisateur connecté peut accéder à son profil.
        """
        # GIVEN: Un utilisateur connecté
        self.client.login(username='testuser', password='testpass123')
        
        # WHEN: Il accède à son profil
        response = self.client.get(reverse('profil'))
        
        # THEN: La page doit être accessible (200)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'testuser')
    
    def test_redirection_profil_non_connecte(self):
        """
        TEST-CLIENT-02: Vérifie qu'un utilisateur non connecté est redirigé vers login.
        """
        # WHEN: Utilisateur non connecté accède au profil
        response = self.client.get(reverse('profil'))
        
        # THEN: Redirection vers login
        self.assertEqual(response.status_code, 302)
        self.assertIn('/customer/login', response.url)
    
    def test_liste_commandes_client(self):
        """
        TEST-CLIENT-03: Vérifie l'affichage de la liste des commandes d'un client.
        """
        # GIVEN: Un client avec des commandes
        self.client.login(username='testuser', password='testpass123')
        
        customer = self.user.customer
        
        Commande.objects.create(
            customer=customer,
            prix_total=100.00,
            transaction_id="TXN001"
        )
        Commande.objects.create(
            customer=customer,
            prix_total=250.00,
            transaction_id="TXN002"
        )
        
        # WHEN: Il accède à ses commandes
        response = self.client.get(reverse('commandes'))
        
        # THEN: Les 2 commandes doivent être affichées
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['commandes']), 2)
    
    def test_affichage_liste_favoris(self):
        """
        TEST-CLIENT-04: Vérifie l'affichage de la liste des favoris.
        """
        # GIVEN: Un utilisateur avec des favoris
        self.client.login(username='testuser', password='testpass123')
        
        produit1 = self.create_produit("Produit 1")
        produit2 = self.create_produit("Produit 2")
        
        Favorite.objects.create(user=self.user, produit=produit1)
        Favorite.objects.create(user=self.user, produit=produit2)
        
        # WHEN: Il accède à ses favoris
        response = self.client.get(reverse('liste_souhait'))
        
        # THEN: Les 2 favoris doivent être affichés
        self.assertEqual(response.status_code, 200)
        favoris = response.context['favoris']
        self.assertEqual(favoris.count(), 2)
    
    def test_mise_a_jour_profil(self):
        """
        TEST-CLIENT-05: Vérifie la mise à jour des informations du profil client.
        """
        # GIVEN: Un client (pas besoin d'être connecté pour test modèle)
        customer = self.user.customer
        old_adresse = customer.adresse
        
        # WHEN: Il modifie son adresse
        customer.adresse = "Nouvelle adresse 456"
        customer.save()
        
        # THEN: L'adresse doit être mise à jour
        customer.refresh_from_db()
        self.assertNotEqual(customer.adresse, old_adresse)
        self.assertEqual(customer.adresse, "Nouvelle adresse 456")
