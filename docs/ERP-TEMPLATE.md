# Modèle ERP générique (grb_erp_template)

Nouvelle entreprise (toute activité) en une commande, sans données restauration/caisse :

    ./ops/provision-erp.sh <slug> "<Nom société>" --ice N --if N --rc N --patente N --city V --email gerant@x.ma
    (--no-publish : ne touche pas au Caddyfile ; DNS à prévoir pour <slug>.grbsys.com)

Contenu : Ventes, Achats, Inventaire, Facturation/comptabilité (l10n_ma), CRM, Contacts, Employés, Parc auto,
Calendrier, Discussion, Tableaux de bord. FR + AR. Devise MAD, tarif public en MAD, TVA 20% prix HT.
Masqués (non désinstallés) : Point de Vente / restauration, Choix de combo, tableaux de bord PdV.
Assistant IA : absent tant qu'une clé API n'est pas saisie (Paramètres > Assistant IA), clé chiffrée.

Fichiers : addons/grb_business_profile, addons/grb_ai_gate, ops/erp_template_setup.py, ops/erp_tenant_setup.py, ops/provision-erp.sh.
Limites : valeurs comptables/fiscales = valeurs de démonstration à confirmer par un comptable ; la base grb_template
(cafés) n'est pas modifiée ; ne pas faire `-u point_of_sale` sans réinstaller grb_business_profile (il remasque les menus).
Les modèles par secteur (agricole, pièces auto, services…) restent à construire : seed de produits/catégories par secteur.
