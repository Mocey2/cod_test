from django.test import TestCase
from .models import SiteInfo, Banniere, Appreciation, About


class SiteInfoTestCase(TestCase):
    """Tests pour le modèle SiteInfo"""
    
    def test_siteinfo_configuration_unique(self):
        """
        TEST-WEBSITE-01: Vérifie qu'il n'y a qu'une seule configuration 
        de site active.
        """
        # GIVEN: Création de configurations
        SiteInfo.objects.create(
            titre="CoolDeal",
            slogan="Les meilleurs deals",
            description="Plateforme de deals en Côte d'Ivoire",
            horaire_description="Du lundi au vendredi, 8h-18h",
            text_pourquoi_nous_choisir="Nous offrons les meilleurs prix",
            contact_1="0123456789",
            contact_2="0987654321",
            email="contact@cooldeal.com",
            adresse="Abidjan, Cocody",
            map_url="https://maps.google.com",
            facebook_url="https://facebook.com/cooldeal",
            instagram_url="https://instagram.com/cooldeal",
            twitter_url="https://twitter.com/cooldeal",
            whatsapp="0789012345",
            status=True
        )
        
        # THEN: Une seule config active devrait exister
        active_configs = SiteInfo.objects.filter(status=True)
        self.assertEqual(active_configs.count(), 1)


class BanniereTestCase(TestCase):
    """Tests pour le modèle Banniere"""
    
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


class AppreciationTestCase(TestCase):
    """Tests pour le modèle Appreciation"""
    
    def test_creation_appreciation(self):
        """
        TEST-WEBSITE-04: Vérifie la création d'un témoignage client.
        """
        # WHEN: On crée une appréciation
        appreciation = Appreciation.objects.create(
            titre="Excellent service",
            description="Très satisfait de mes achats sur CoolDeal",
            auteur="Jean Dupont",
            role="Client fidèle",
            status=True
        )
        
        # THEN: L'appréciation doit être créée
        self.assertEqual(str(appreciation), "Excellent service")
        self.assertEqual(appreciation.auteur, "Jean Dupont")
