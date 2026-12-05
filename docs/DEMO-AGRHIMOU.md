# Démo ERP « Agrhimou » (Kénitra) — scénario de présentation (15 min)

**URL** : https://demo.algharbtech.ma — base `demo.algharbtech.ma` (clone de `grb_template`, aucun autre tenant touché).
**Identifiants** : fichier `tenants/demo.algharbtech.ma.credentials` (mode 600, hors dépôt de docs). Comptes : `gerant` (admin, FR), `commercial` (ventes, **arabe/RTL**), `magasinier` (stock + achats, FR).
Régénérer : `ops/reset-password.sh demo.algharbtech.ma <login>`.

> ⚠️ **Hypothèse** : aucune information publique n'a été trouvée sur la société « Agrhimou » (recherches web FR/AR sans résultat). L'activité de la démo — **distribution d'intrants et de matériel agricoles dans le Gharb** (engrais, semences, protection des cultures, irrigation, alimentation animale, petit matériel) — est **déduite** du lieu (Kénitra, capitale agricole du Gharb) ; à confirmer avec le client et à adapter.

## Ce qui est réel / ce qui est fictif

| Réel (fonctionne vraiment) | Fictif / démo |
|---|---|
| Ventes → livraison → facture → paiement, Achats → réception → facture fournisseur → paiement, stocks (quants, valorisation, règles de réapprovisionnement), CRM, comptabilité (écritures, TVA, journaux), tableaux de bord, rapports PDF, FR/AR + RTL, mobile | Nom d'entreprise utilisé tel quel ; **adresse, téléphone, e-mail, RIB, banque, ICE/IF/RC/Patente/capital : valeurs inventées** |
| Plan comptable marocain (`l10n_ma`), devise MAD | **Tous les clients, fournisseurs, employés, véhicules, produits, prix, coûts** (aucune marque réelle) |
| Mise en page des documents (logo, couleurs, pied de page légal, ICE client) | **Taux de TVA (20 %) et comptabilité : valeurs de démonstration, à valider par un expert-comptable — aucune conformité légale revendiquée** (pas de télédéclaration DGI, pas de facturation électronique, pas de paie CNSS/IR) |
| | ~65 commandes sur 70 jours générées par script (dates antidatées) ; logo dessiné pour la démo (épi de blé), pas une marque réelle |
| | Produits phytosanitaires : exemple de catalogue seulement (réglementation/agrément à vérifier) |

## Données
24 articles (6 familles, noms FR + AR), 6 fournisseurs, 17 clients (fermes, coopératives — noms parfois bilingues), 11 bons de commande, ~65 commandes clients (devis, confirmées, livrées, facturées, payées, impayées), 6 règles de réapprovisionnement, 5 opportunités CRM, 5 employés, 2 véhicules. Documents : en-tête Agrhimou + ICE, pied de page `ICE · IF · RC · Patente`.

## Scénario (15 min)
1. **(1 min) Connexion** `gerant` → arrive sur **Tableaux de bord** (ventes mensuelles, top clients). *Limite connue : certains tableaux du module standard affichent « $ » dans les tableaux de détail ; les KPI sont en DH.* Pour des montants 100 % en DH, utiliser **Ventes > Analyse**.
2. **(3 min) Vente complète** — Ventes > Devis > *Nouveau* : client *Ferme Ouled Slama*, 20 × Engrais NPK + 3 × Gaine goutte-à-goutte → **Confirmer** → bouton **Livraison** > **Valider** → **Créer une facture** > Confirmer > **Enregistrer un paiement**. Montrer le **PDF de la facture** (logo, ICE client + société, IF, RC, Patente).
3. **(2 min) Achat** — Achats > *Nouveau* : *Maghreb Fertil SARL*, 100 × Urée → Confirmer → **Réception** > Valider → **Créer facture fournisseur** (date) > Confirmer > Payer. Le stock augmente.
4. **(2 min) Stock** — Inventaire > Produits : quantités, valorisation ; Inventaire > Opérations > Réapprovisionnement (règles min/max → « à commander »).
5. **(2 min) Comptabilité** — Facturation > Clients > Factures : impayées (9) ; Comptabilité > Rapports : balance âgée, TVA, grand livre (valeurs démo).
6. **(1 min) CRM** — pipeline de 5 opportunités (équipement goutte-à-goutte 25 ha, contrat annuel engrais…).
7. **(2 min) Arabe + mobile** — se connecter avec `commercial` : interface **RTL**, produits en arabe ; ouvrir sur téléphone : menu ≡ (apps + sections), listes en cartes.
8. **(2 min) Questions** : adaptation (champs, rapports, tarification, SMS/WhatsApp, e-facture), hébergement, formation.

## Vérifié (Playwright, Chromium, https://demo.algharbtech.ma)
Bureau 1366×850 (FR) : 10 vues clés sans erreur · parcours UI complet vente (devis→commande→livraison→facture→paiement) et achat (RFQ→réception→facture→paiement) · mobile 390×844 : listes sans débordement, menu ≡ · arabe `commercial` : `dir=rtl`, bureau + mobile · PDF facture : ICE/IF/RC/Patente, MAD, pas de « $ ».
Scripts : `ops/demo_agrhimou_seed.py` (re-création complète), `ops/demo_agrhimou_check.cjs`, `ops/demo_agrhimou_flow.cjs`.
**Non vérifié** : Safari/iOS réel, impression papier, tous les écrans de configuration, envoi d'e-mail/SMS (désactivés), performance sous charge.

## Hors périmètre / à faire pour une vraie mise en production
Données réelles (ICE, adresses, RIB), validation comptable de la TVA/plan, utilisateurs et droits, sauvegardes (`ops/backup.sh` couvre déjà ce tenant), DNS/e-mail sortant.
