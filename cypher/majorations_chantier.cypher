// Majorations du temps de pose déclenchées par le chantier.
// Paramètres : $depose, $etage, $ascenseur, $acces_difficile, $hyper_centre.
MATCH (m:Majoration)
WHERE
  // Dépose totale de l'ancienne menuiserie.
  (m.declencheur = 'depose' AND $depose)
  // À partir du 2e étage sans ascenseur, ou accès difficile signalé dans les notes.
  OR (m.declencheur = 'acces' AND (($etage >= 2 AND $ascenseur = false) OR $acces_difficile))
  // Hyper-centre piéton ou zone protégée.
  OR (m.declencheur = 'hyper_centre' AND $hyper_centre)
RETURN m.code AS code, m.libelle AS libelle, m.pct AS pct, m.mention AS mention
ORDER BY code
