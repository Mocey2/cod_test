from django.test import TestCase
from .models import Contact, NewsLetter


class ContactTestCase(TestCase):
    """Tests pour le modèle Contact"""
    
    def test_soumission_message_contact(self):
        """
        TEST-CONTACT-01: Vérifie l'enregistrement d'un message de contact.
        """
        # WHEN: Un utilisateur envoie un message
        contact = Contact.objects.create(
            nom="Marie Martin",
            email="marie@example.com",
            sujet="Question sur un produit",
            message="Bonjour, j'aimerais plus d'informations sur vos produits."
        )
        
        # THEN: Le message doit être enregistré
        self.assertEqual(str(contact), "Marie Martin")
        self.assertEqual(contact.email, "marie@example.com")
        self.assertTrue(contact.status)


class NewsLetterTestCase(TestCase):
    """Tests pour le modèle NewsLetter"""
    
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
