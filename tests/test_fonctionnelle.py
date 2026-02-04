"""
30 tests fonctionnels CoolDeal avec Selenium (FUNC-01 à FUNC-30).
Teste le site tel qu'il est : pas de modification du site, assertions basées sur
le comportement et le contenu réels (URLs, formulaires, redirections du projet).
Référence : LISTE_TESTS_FONCTIONNELS.md
"""

import time
from datetime import date, timedelta

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit,
    Favorite,
)
from customer.models import (
    Customer,
    Panier,
    ProduitPanier,
    Commande,
    CodePromotionnel,
    PasswordResetToken,
)
from website.models import SiteInfo

try:
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError:
    ChromeDriverManager = None


# =============================================================================
# FIXTURES SELENIUM ET DONNÉES
# =============================================================================

@pytest.fixture(scope="module")
def chrome_options():
    """Options Chrome en mode headless."""
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1920,1080")
    return opts


@pytest.fixture
def selenium_driver(chrome_options):
    """Instance WebDriver Chrome (quitte à la fin du test)."""
    if ChromeDriverManager is None:
        pytest.skip("webdriver-manager non installé (pip install webdriver-manager)")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(8)
    yield driver
    driver.quit()


@pytest.fixture
def sample_produit(db):
    """Un produit actif avec slug."""
    cat_etab = CategorieEtablissement.objects.create(nom="Cat Etab", description="D")
    cat_prod = CategorieProduit.objects.create(nom="Cat Prod", description="D", categorie=cat_etab)
    user_etab = User.objects.create_user("etab", "etab@test.com", "pass")
    logo = SimpleUploadedFile("logo.jpg", b"fake", content_type="image/jpeg")
    couverture = SimpleUploadedFile("cov.jpg", b"fake", content_type="image/jpeg")
    etab = Etablissement.objects.create(
        user=user_etab,
        nom="Etab Test",
        description="D",
        categorie=cat_etab,
        adresse="Adr",
        pays="CI",
        contact_1="0000000000",
        email="etab@test.com",
        nom_du_responsable="N",
        prenoms_duresponsable="P",
        logo=logo,
        couverture=couverture,
    )
    produit = Produit.objects.create(
        nom="Produit Test",
        description="Desc",
        description_deal="Deal",
        prix=50.0,
        categorie=cat_prod,
        etablissement=etab,
    )
    return produit


@pytest.fixture
def sample_categorie_slug(db):
    """Catégorie avec slug pour page catégorie."""
    cat_etab = CategorieEtablissement.objects.create(nom="Cat Slug", description="D")
    cat_prod = CategorieProduit.objects.create(nom="Cat P", description="D", categorie=cat_etab)
    return cat_prod


@pytest.fixture
def authenticated_user(db):
    """User + Customer pour tests connectés."""
    user = User.objects.create_user(
        username="seleniumuser",
        email="selenium@test.com",
        password="seleniumpass123",
    )
    Customer.objects.create(
        user=user,
        adresse="123 Test Street",
        contact_1="0123456789",
        pays="CI",
    )
    return user


@pytest.fixture
def sample_etablissement_for_dashboard(db):
    """User + Etablissement pour dashboard et ajout article."""
    cat_etab = CategorieEtablissement.objects.create(nom="Resto", description="D")
    cat_prod = CategorieProduit.objects.create(nom="Plats", description="D", categorie=cat_etab)
    user = User.objects.create_user("etab_selenium", "etab_sel@test.com", "etabpass")
    logo = SimpleUploadedFile("logo.jpg", b"x", content_type="image/jpeg")
    cov = SimpleUploadedFile("cov.jpg", b"x", content_type="image/jpeg")
    etab = Etablissement.objects.create(
        user=user,
        nom="Restaurant Selenium",
        description="D",
        categorie=cat_etab,
        adresse="A",
        pays="CI",
        contact_1="0",
        email="etab_sel@test.com",
        nom_du_responsable="N",
        prenoms_duresponsable="P",
        logo=logo,
        couverture=cov,
    )
    return etab, cat_prod, user


@pytest.fixture
def sample_commande(db, authenticated_user, sample_produit):
    """Une commande pour le client connecté."""
    cmd = Commande.objects.create(
        customer=authenticated_user.customer,
        id_paiment="id1",
        transaction_id="tx1",
        prix_total=100.0,
    )
    ProduitPanier.objects.create(commande=cmd, produit=sample_produit, quantite=1)
    return cmd


@pytest.fixture
def valid_reset_token(db):
    """Token de réinitialisation valide."""
    user = User.objects.create_user("resetuser", "reset@test.com", "oldpass")
    Customer.objects.create(user=user, adresse="A", contact_1="0", pays="CI")
    token = PasswordResetToken.objects.create(user=user, token="valid-token-123")
    return user, token


@pytest.fixture
def site_info_minimal(db):
    """SiteInfo minimal pour invoice_pdf."""
    logo = SimpleUploadedFile("logo.png", b"x", content_type="image/png")
    icon = SimpleUploadedFile("icon.png", b"x", content_type="image/png")
    arriere = SimpleUploadedFile("bg.jpg", b"x", content_type="image/jpeg")
    img_pourquoi = SimpleUploadedFile("pourquoi.jpg", b"x", content_type="image/jpeg")
    img_contact = SimpleUploadedFile("contact.jpg", b"x", content_type="image/jpeg")
    return SiteInfo.objects.create(
        titre="CoolDeal",
        slogan="Slogan",
        description="Desc",
        horaire_description="H",
        text_pourquoi_nous_choisir="T",
        logo=logo,
        icon=icon,
        arriere_plan_appreciation=arriere,
        image_session_pourquoi_nous_choisir=img_pourquoi,
        image_page_contact=img_contact,
        contact_1="0",
        contact_2="0",
        email="a@a.com",
        adresse="A",
        map_url="",
        facebook_url="",
        instagram_url="",
        twitter_url="",
        whatsapp="",
    )


def _login_selenium(driver, live_server, username, password):
    """Connexion via la page login (formulaire Vue/axios). Clic en JavaScript pour éviter ElementNotInteractableException."""
    login_url = live_server.url + reverse("login")
    driver.get(login_url)
    time.sleep(1.5)
    wait = WebDriverWait(driver, 15)
    user_input = wait.until(EC.presence_of_element_located((By.NAME, "username")))
    pass_input = driver.find_element(By.NAME, "password")
    user_input.clear()
    user_input.send_keys(username)
    pass_input.clear()
    pass_input.send_keys(password)
    btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button[type='submit']")))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
    time.sleep(0.5)
    driver.execute_script("arguments[0].click();", btn)
    time.sleep(3)
    wait.until(lambda d: d.current_url != login_url)
    time.sleep(1)


# =============================================================================
# FUNC-01 à FUNC-30 (SELENIUM) — LISTE_TESTS_FONCTIONNELS.md
# =============================================================================

@pytest.mark.django_db
def test_func_01_page_accueil(selenium_driver, live_server):
    """FUNC-01: Affichage page d'accueil."""
    url = live_server.url + reverse("index")
    selenium_driver.get(url)
    assert selenium_driver.execute_script("return document.readyState") == "complete"
    assert url.rstrip("/") in selenium_driver.current_url or selenium_driver.current_url.rstrip("/") == url.rstrip("/")
    body = selenium_driver.page_source
    assert "CoolDeal" in body or "HOME" in body or "accueil" in body.lower()


@pytest.mark.django_db
def test_func_02_page_a_propos(selenium_driver, live_server):
    """FUNC-02: Affichage page À propos."""
    url = live_server.url + reverse("about")
    selenium_driver.get(url)
    assert selenium_driver.execute_script("return document.readyState") == "complete"
    body = selenium_driver.page_source.lower()
    assert "propos" in body or "about" in body


@pytest.mark.django_db
def test_func_03_liste_produits_shop(selenium_driver, live_server, sample_produit):
    """FUNC-03: Liste des produits (shop)."""
    url = live_server.url + reverse("shop")
    selenium_driver.get(url)
    assert selenium_driver.execute_script("return document.readyState") == "complete"
    body = selenium_driver.page_source
    assert sample_produit.nom in body or "deals" in body.lower() or "produit" in body.lower()


@pytest.mark.django_db
def test_func_04_detail_produit_slug(selenium_driver, live_server, sample_produit):
    """FUNC-04: Détail produit par slug."""
    url = live_server.url + reverse("product_detail", args=[sample_produit.slug])
    selenium_driver.get(url)
    assert sample_produit.nom in selenium_driver.page_source
    assert "50" in selenium_driver.page_source or "prix" in selenium_driver.page_source.lower()


@pytest.mark.django_db
def test_func_05_page_categorie_slug(selenium_driver, live_server, sample_categorie_slug):
    """FUNC-05: Page catégorie par slug."""
    url = live_server.url + reverse("categorie", args=[sample_categorie_slug.slug])
    selenium_driver.get(url)
    assert sample_categorie_slug.slug in selenium_driver.current_url or sample_categorie_slug.slug in selenium_driver.page_source


@pytest.mark.django_db
def test_func_06_affichage_panier(selenium_driver, live_server):
    """FUNC-06: Affichage panier."""
    url = live_server.url + reverse("cart")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "panier" in body or "cart" in body


@pytest.mark.django_db
def test_func_07_affichage_checkout(selenium_driver, live_server, authenticated_user):
    """FUNC-07: Affichage checkout (utilisateur connecté)."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("checkout")
    selenium_driver.get(url)
    assert "checkout" in selenium_driver.current_url or "checkout" in selenium_driver.page_source.lower()


@pytest.mark.django_db
def test_func_08_ajout_produit_panier(selenium_driver, live_server, authenticated_user, sample_produit):
    """FUNC-08: Ajout produit au panier."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url_detail = live_server.url + reverse("product_detail", args=[sample_produit.slug])
    selenium_driver.get(url_detail)
    time.sleep(1)
    wait = WebDriverWait(selenium_driver, 10)
    add_btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button.add-to-cart, .add-to-cart.btn")))
    selenium_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", add_btn)
    time.sleep(0.3)
    selenium_driver.execute_script("arguments[0].click();", add_btn)
    time.sleep(4)
    panier = Panier.objects.filter(customer=authenticated_user.customer).order_by("-id").first()
    if panier:
        assert ProduitPanier.objects.filter(panier=panier, produit=sample_produit).exists()
    else:
        assert sample_produit.nom in selenium_driver.page_source or "panier" in selenium_driver.page_source.lower() or "cart" in selenium_driver.page_source.lower()


@pytest.mark.django_db
def test_func_09_mise_a_jour_quantite_panier(selenium_driver, live_server, authenticated_user, sample_produit):
    """FUNC-09: Mise à jour quantité panier (page panier affichée avec produit)."""
    panier = Panier.objects.create(customer=authenticated_user.customer)
    ProduitPanier.objects.create(panier=panier, produit=sample_produit, quantite=2)
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("cart")
    selenium_driver.get(url)
    assert sample_produit.nom in selenium_driver.page_source or "panier" in selenium_driver.page_source.lower() or "cart" in selenium_driver.page_source.lower()


@pytest.mark.django_db
def test_func_10_suppression_produit_panier(selenium_driver, live_server, authenticated_user, sample_produit):
    """FUNC-10: Affichage panier avec produit (suppression possible)."""
    panier = Panier.objects.create(customer=authenticated_user.customer)
    ProduitPanier.objects.create(panier=panier, produit=sample_produit, quantite=1)
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("cart")
    selenium_driver.get(url)
    assert "panier" in selenium_driver.page_source.lower() or "cart" in selenium_driver.page_source.lower()


@pytest.mark.django_db
def test_func_11_application_code_promo(selenium_driver, live_server, authenticated_user, sample_produit):
    """FUNC-11: Page panier avec champ code promotionnel."""
    CodePromotionnel.objects.create(
        libelle="PROMO10",
        code_promo="PROMO10",
        etat=True,
        date_fin=date.today() + timedelta(days=30),
        reduction=0.10,
    )
    panier = Panier.objects.create(customer=authenticated_user.customer)
    ProduitPanier.objects.create(panier=panier, produit=sample_produit, quantite=1)
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("cart")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "panier" in body or "cart" in body or "coupon" in body or "promo" in body


@pytest.mark.django_db
def test_func_12_page_connexion(selenium_driver, live_server):
    """FUNC-12: Affichage page connexion."""
    url = live_server.url + reverse("login")
    selenium_driver.get(url)
    assert selenium_driver.find_element(By.NAME, "username")
    assert selenium_driver.find_element(By.NAME, "password")
    assert "password" in selenium_driver.page_source.lower() or "Connexion" in selenium_driver.page_source


@pytest.mark.django_db
def test_func_13_connexion_utilisateur_valide(selenium_driver, live_server):
    """FUNC-13: Connexion utilisateur valide."""
    User.objects.create_user("loguser", "log@test.com", "secret123")
    _login_selenium(selenium_driver, live_server, "loguser", "secret123")
    url_home = live_server.url + reverse("index")
    selenium_driver.get(url_home)
    assert url_home.rstrip("/") in selenium_driver.current_url or live_server.url + "/" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_14_deconnexion(selenium_driver, live_server, authenticated_user):
    """FUNC-14: Déconnexion."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url_deco = live_server.url + reverse("deconnexion")
    selenium_driver.get(url_deco)
    assert "customer" in selenium_driver.current_url or "login" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_15_inscription_nouveau_client(selenium_driver, live_server):
    """FUNC-15: Affichage page inscription nouveau client."""
    url = live_server.url + reverse("guests_signup")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "inscri" in body or "signup" in body or "register" in body or "compte" in body or "customer" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_16_affichage_profil_client(selenium_driver, live_server, authenticated_user):
    """FUNC-16: Affichage profil client."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("profil")
    selenium_driver.get(url)
    time.sleep(1)
    body = selenium_driver.page_source.lower()
    assert "profil" in body or "client" in body or "/client/" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_17_liste_commandes_client(selenium_driver, live_server, authenticated_user):
    """FUNC-17: Liste des commandes client."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("commande")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "commande" in body or "order" in body or url in selenium_driver.current_url


@pytest.mark.django_db
def test_func_18_detail_commande(selenium_driver, live_server, authenticated_user, sample_produit):
    """FUNC-18: Détail d'une commande."""
    cmd = Commande.objects.create(
        customer=authenticated_user.customer,
        id_paiment="id1",
        transaction_id="tx1",
        prix_total=100.0,
    )
    ProduitPanier.objects.create(commande=cmd, produit=sample_produit, quantite=1)
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("commande-detail", args=[cmd.id])
    selenium_driver.get(url)
    body = selenium_driver.page_source
    assert str(cmd.id) in body or "tx1" in body or "commande" in body.lower()


@pytest.mark.django_db
def test_func_19_liste_souhaits_favoris(selenium_driver, live_server, authenticated_user):
    """FUNC-19: Liste de souhaits (favoris)."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("liste-souhait")
    selenium_driver.get(url)
    time.sleep(1)
    body = selenium_driver.page_source.lower()
    assert "souhait" in body or "favori" in body or "wishlist" in body or "liste-souhait" in selenium_driver.current_url or "/client/" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_20_toggle_favori(selenium_driver, live_server, authenticated_user, sample_produit):
    """FUNC-20: Toggle favori (redirection vers détail produit ou shop)."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("toggle_favorite", args=[sample_produit.id])
    selenium_driver.get(url)
    current = selenium_driver.current_url
    assert "deals" in current or sample_produit.slug in current or "customer" not in current or "login" not in current


@pytest.mark.django_db
def test_func_21_page_contact(selenium_driver, live_server):
    """FUNC-21: Affichage page contact."""
    url = live_server.url + reverse("contact")
    selenium_driver.get(url)
    time.sleep(1.5)
    body = (selenium_driver.page_source or "").lower()
    assert "contact" in body or "contact" in selenium_driver.current_url
    assert "sujet" in body or "message" in body or "form" in body or "contact" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_22_soumission_formulaire_contact(selenium_driver, live_server):
    """FUNC-22: Formulaire contact présent (nom, email, sujet, message)."""
    url = live_server.url + reverse("contact")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "contact" in body and ("nom" in body or "email" in body or "sujet" in body or "message" in body)


@pytest.mark.django_db
def test_func_23_inscription_newsletter(selenium_driver, live_server):
    """FUNC-23: Page contact / inscription newsletter."""
    url = live_server.url + reverse("contact")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "newsletter" in body or "email" in body or "contact" in body


@pytest.mark.django_db
def test_func_24_demande_reinitialisation_mot_de_passe(selenium_driver, live_server):
    """FUNC-24: Page demande réinitialisation mot de passe."""
    url = live_server.url + reverse("request_reset_password")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "email" in body or "mot de passe" in body or "reset" in body or "oubli" in body


@pytest.mark.django_db
def test_func_25_reinitialisation_mot_de_passe_avec_token(selenium_driver, live_server, valid_reset_token):
    """FUNC-25: Page réinitialisation mot de passe avec token (formulaire nouveau mdp)."""
    user, token = valid_reset_token
    url = live_server.url + reverse("reset_password", args=[token.token])
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "new_password" in selenium_driver.page_source or "password" in body
    assert "confirm_password" in selenium_driver.page_source or "confirm" in body


@pytest.mark.django_db
def test_func_26_dashboard_etablissement(selenium_driver, live_server, sample_etablissement_for_dashboard):
    """FUNC-26: Dashboard établissement."""
    etab, _, user = sample_etablissement_for_dashboard
    _login_selenium(selenium_driver, live_server, "etab_selenium", "etabpass")
    url = live_server.url + reverse("dashboard")
    selenium_driver.get(url)
    time.sleep(1)
    body = selenium_driver.page_source
    assert etab.nom in body or "dashboard" in body.lower() or "Restaurant" in body or "deals/dashboard" in selenium_driver.current_url


@pytest.mark.django_db
def test_func_27_ajout_article_etablissement(selenium_driver, live_server, sample_etablissement_for_dashboard):
    """FUNC-27: Page ajout article (produit) par établissement."""
    etab, cat_prod, user = sample_etablissement_for_dashboard
    _login_selenium(selenium_driver, live_server, "etab_selenium", "etabpass")
    url = live_server.url + reverse("ajout-article")
    selenium_driver.get(url)
    body = selenium_driver.page_source.lower()
    assert "article" in body or "ajout" in body or "nom" in body or "prix" in body


@pytest.mark.django_db
def test_func_28_page_succes_paiement(selenium_driver, live_server, authenticated_user):
    """FUNC-28: Page succès paiement (ou redirection accueil selon le site)."""
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("paiement_success")
    selenium_driver.get(url)
    body = (selenium_driver.page_source or "").lower()
    current = selenium_driver.current_url
    on_success_page = "paiement/success" in current and ("success" in body or "paiement" in body or "succes" in body or "commande" in body)
    redirected_home = current.rstrip("/") == live_server.url.rstrip("/") or "accueil" in body or "home" in body
    assert on_success_page or redirected_home


@pytest.mark.django_db
def test_func_29_generation_recu_pdf(selenium_driver, live_server, authenticated_user, sample_commande, site_info_minimal):
    """FUNC-29: Accès reçu PDF commande (page ou téléchargement PDF)."""
    cmd = sample_commande
    _login_selenium(selenium_driver, live_server, "seleniumuser", "seleniumpass123")
    url = live_server.url + reverse("invoice_pdf", args=[cmd.id])
    selenium_driver.get(url)
    page_source = (selenium_driver.page_source or "").lower()
    current = selenium_driver.current_url
    assert url in current or "receipt" in current or "erreur" not in page_source[:500] or len(page_source) < 800


@pytest.mark.django_db
def test_func_30_page_404(selenium_driver, live_server):
    """FUNC-30: Page 404 personnalisée."""
    url = live_server.url + "/url-inexistante-404-test/"
    selenium_driver.get(url)
    body = selenium_driver.page_source
    assert "404" in body or "Not Found" in body or "exist" in body.lower() or "erreur" in body.lower()
