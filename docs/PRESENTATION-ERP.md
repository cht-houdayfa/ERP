# Votre ERP, simple, bilingue et à votre image

**Une seule application pour piloter vos ventes, vos achats, votre stock et votre comptabilité, en français comme en arabe, depuis un ordinateur ou un téléphone.**

---

## Pour qui ?

Notre ERP s'adresse aux dirigeants de PME et d'entreprises de plus grande taille au Maroc, **tous secteurs confondus** : distribution, négoce, services, industrie légère, etc. Il convient aux structures qui veulent sortir des fichiers Excel et des outils dispersés, et suivre au même endroit leurs clients, leurs fournisseurs, leur stock et leur facturation.

La plateforme est personnalisée à votre image : votre nom, votre logo, vos couleurs. Elle est hébergée et accessible en **HTTPS**.

---

## Ce que vous gérez

| Module | Ce que cela vous apporte |
|---|---|
| **Ventes** | Du devis à la commande, puis à la livraison, à la facture et au paiement : une chaîne continue, sans ressaisie. |
| **Achats** | Demande de prix, commande fournisseur, réception, facture fournisseur et paiement, avec mise à jour automatique du stock. |
| **Inventaire** | Quantités en stock, valorisation et **règles de réapprovisionnement** (minimum / maximum) qui signalent ce qu'il faut commander. |
| **Facturation et comptabilité** | Factures clients et fournisseurs, paiements, écritures, journaux. Plan comptable marocain (`l10n_ma`) et devise **MAD**. |
| **CRM** | Suivi des opportunités commerciales dans un pipeline visuel. |
| **Contacts** | Fiches clients et fournisseurs centralisées. |
| **Employés** | Fiches du personnel. |
| **Parc automobile** | Suivi des véhicules de l'entreprise. |
| **Calendrier** | Agenda et rendez-vous. |
| **Discussion** | Messagerie interne rattachée aux documents. |
| **Tableaux de bord** | Vue d'ensemble : devis, commandes, revenu, commande moyenne, ventes mensuelles, meilleurs clients. |

Les **ICE, IF, RC et Patente** de votre société sont imprimés sur vos documents (en-tête et pied de page).

---

## Une journée type : vente et achat de bout en bout

**Côté vente**
1. Le commercial crée un **devis** pour un client et le confirme en **commande**.
2. Le magasinier valide la **livraison** ; le stock est mis à jour.
3. La facture est créée à partir de la commande, validée, puis le **paiement** est enregistré.
4. Le **PDF de la facture** reprend votre logo et vos mentions légales.

**Côté achat**
1. Le magasinier ou le gérant établit une **demande de prix** et la confirme en commande fournisseur.
2. À l'arrivée de la marchandise, la **réception** est validée : le stock augmente.
3. La **facture fournisseur** est créée, validée et payée.

Ces deux parcours, de la commande au paiement, ont été **testés de bout en bout** dans l'interface.

Le gérant suit ensuite l'activité sur les tableaux de bord, les factures impayées, les rapports comptables standard de la plateforme et le pipeline CRM.

---

## Bilingue français / arabe, et utilisable sur mobile

- **Français et arabe** : chaque utilisateur choisit sa langue. En arabe, l'interface bascule en **écriture de droite à gauche (RTL)**. Les fiches produits peuvent porter des noms en français et en arabe.
- **Ordinateur et mobile** : l'interface s'adapte à l'écran du téléphone (menu ≡, listes présentées en cartes). Ces affichages ont été testés sur ordinateur et sur écran mobile.

---

## Personnalisation à votre image

- **Identité visuelle** : nom de l'entreprise, logo et couleurs sont personnalisables et se retrouvent sur l'interface et sur vos documents.
- **Documents** : en-tête, pied de page légal (ICE, IF, RC, Patente), ICE du client.
- **Adaptation à votre activité** : champs, rapports et catalogue de produits peuvent être adaptés à votre métier lors de la mise en route.

---

## Sécurité et maîtrise des données

- **Accès par rôles** : chaque collaborateur dispose de son compte et de droits adaptés à sa fonction (par exemple gérant, commercial, magasinier).
- **Connexion chiffrée** : la plateforme est servie en HTTPS.
- **Assistant IA de rédaction : optionnel.** Il est **désactivé par défaut**. Il n'apparaît que si **vous fournissez votre propre clé API** auprès du fournisseur de votre choix ; la clé est **enregistrée chiffrée**. À noter : lorsque l'assistant est activé, **les textes que vous saisissez dans cette fonction sont envoyés au fournisseur choisi**. Vous gardez donc la décision de l'activer ou non.
- **Sauvegardes** : les modalités sont à définir ensemble pour votre mise en production (voir ci-dessous).

---

## Mise en route

1. **Cadrage** : échange sur votre activité, vos circuits de vente, d'achat et de stock.
2. **Création de votre société** à partir de notre **modèle ERP générique**, créé en une commande, avec vos informations légales (ICE, IF, RC, Patente), votre ville et votre contact gérant.
3. **Personnalisation** : nom, logo, couleurs, documents.
4. **Données réelles** : import ou saisie de vos clients, fournisseurs, produits et prix.
5. **Comptabilité** : paramétrage du plan comptable et de la TVA, **à faire valider par votre expert-comptable**.
6. **Utilisateurs et droits** : création des comptes et attribution des rôles.
7. **Formation** et lancement.

---

## Aperçu

Captures d'écran de la démonstration (dossier `docs/screenshots/` du dépôt ; données de démonstration fictives) :

| Fichier | Ce que l'on y voit |
|---|---|
| `dashboard.jpg` | Tableau de bord : indicateurs Devis, Commandes, Revenu, Commande moyenne, courbe des ventes mensuelles, meilleurs devis et meilleures commandes clients, montants en DH. |
| `quotations.jpg` | Liste des devis avec statuts, vendeurs et totaux en DH. |
| `invoice-print.jpg` | Facture imprimable : lignes, TVA 20 %, total en DH et en toutes lettres, pied de page ICE / IF / RC / Patente. |
| `purchase-orders.jpg` | Bons de commande fournisseurs avec statuts de facturation. |
| `products.jpg`, `products-ar.jpg` | Catalogue de produits en français et en arabe. |
| `crm.jpg` | Pipeline CRM en colonnes (Nouveau, Qualifié, Proposition, Gagné). |
| `ar-quotations.jpg` | Liste des devis en **arabe, mise en page de droite à gauche**. |
| `m-quotations.jpg` | Liste des devis sur **mobile** : cartes lisibles avec client, montant et statut. |

> Ces images proviennent d'une démonstration en ligne (`https://demo.algharbtech.ma`) sur une société fictive (« Société Démo »). Les noms de clients, les montants et les produits sont des exemples.

---

## Démonstration de 15 minutes

Nous vous proposons une démonstration guidée sur un environnement d'exemple, selon le scénario suivant :

1. Connexion et tableau de bord
2. Une vente complète (devis, livraison, facture, paiement)
3. Un achat (commande, réception, facture fournisseur, paiement)
4. Stock et réapprovisionnement
5. Comptabilité : factures impayées et rapports
6. CRM
7. Interface en arabe et affichage mobile
8. Vos questions

**Important** : les données de la démonstration (société, clients, fournisseurs, produits, prix, coordonnées, ICE, etc.) sont **entièrement fictives**. L'activité d'exemple est une hypothèse de démonstration, pas une société réelle.

---

## Points à valider ensemble / hors périmètre de la démo

Pour être transparents, voici ce que la démonstration **ne couvre pas** ou n'a **pas vérifié** :

- **Comptabilité et fiscalité** : les paramètres comptables et le taux de TVA affichés sont des **valeurs de démonstration, à faire valider par votre expert-comptable**. Nous ne revendiquons ici aucune conformité légale ou fiscale, ni de télédéclaration DGI, ni de facturation électronique, ni de paie.
- **Navigateurs et appareils** : l'affichage sur Safari / iOS réel n'a pas été vérifié.
- **Impression papier** : non vérifiée (les PDF ont été contrôlés à l'écran).
- **Envoi d'e-mails et de SMS** : non vérifiés dans la démo.
- **Paiement en ligne** : non couvert.
- **Charge et performance** : non évaluées.
- **Écrans de configuration** : tous n'ont pas été passés en revue.
- **Mise en production** : données réelles (ICE, adresses, RIB), utilisateurs et droits, sauvegardes, nom de domaine et e-mail sortant à définir ensemble.
- **Modèles par secteur** : le modèle actuel est générique ; des modèles spécifiques à votre métier (catalogue, catégories) restent à construire selon vos besoins.
- **Tarification** : sur devis.

---

## Résumé en arabe

**نظام ERP لإدارة المؤسسات المغربية**

نقدّم نظام تخطيط موارد المؤسسة (ERP) معروضًا بعلامتكم الخاصة (اسم الشركة والشعار والألوان)، ومستضافًا عبر اتصال آمن HTTPS.
يغطي النظام المبيعات والمشتريات والمخزون والفوترة والمحاسبة (مع المخطط المحاسبي المغربي والدرهم)، إضافة إلى إدارة العلاقات مع الزبناء والموظفين وأسطول السيارات والتقويم ولوحات القيادة.
تم اختبار دورة البيع (من عرض السعر إلى الدفع) ودورة الشراء (من طلب الأسعار إلى الدفع).
الواجهة متوفرة بالفرنسية والعربية (من اليمين إلى اليسار) وتعمل على الحاسوب والهاتف.
تُحدَّد صلاحيات المستخدمين حسب أدوارهم (مسيّر، تاجر، أمين مخزن).
مساعد الكتابة بالذكاء الاصطناعي اختياري ومعطّل افتراضيًا، ولا يُفعَّل إلا بمفتاح API خاص بكم يُحفظ مشفّرًا، وتُرسَل النصوص المُدخلة إلى المزوّد الذي تختارونه.
إعدادات المحاسبة والضريبة في العرض التجريبي قيم للتجربة فقط ويجب أن يعتمدها خبيركم المحاسب.
بعض النقاط لم يتم التحقق منها بعد (مثل الطباعة وإرسال البريد والرسائل وأداء النظام تحت الضغط) وسنناقشها معًا.
الأسعار حسب عرض السعر. نقترح عليكم عرضًا توضيحيًا مدته 15 دقيقة.
