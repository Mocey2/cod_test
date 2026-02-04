"""
Tests de performance CoolDeal — Locust
Référence : PLAN_TESTS_PERFORMANCE_LOCUST.md
Uniquement utilisateurs anonymes et URLs publiques existantes (site inchangé).
"""

from locust import HttpUser, task, between


class CoolDealAnonymousUser(HttpUser):
    """
    Utilisateur anonyme : pages publiques uniquement (accueil, shop, panier, connexion, contact, etc.).
    Aucun slug produit/catégorie, aucun POST — uniquement des GET sur des URLs qui existent.
    """

    wait_time = between(1, 3)

    @task(weight=25)
    def accueil(self):
        self.client.get("/")

    @task(weight=20)
    def shop_liste(self):
        self.client.get("/deals/")

    @task(weight=10)
    def panier(self):
        self.client.get("/deals/cart")

    @task(weight=10)
    def page_connexion(self):
        self.client.get("/customer/")

    @task(weight=10)
    def page_inscription(self):
        self.client.get("/customer/signup")

    @task(weight=10)
    def a_propos(self):
        self.client.get("/a-propos")

    @task(weight=10)
    def contact(self):
        self.client.get("/contact/")

    @task(weight=5)
    def reset_password_page(self):
        self.client.get("/customer/reset-password/")
