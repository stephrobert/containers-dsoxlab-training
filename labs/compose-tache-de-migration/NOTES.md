# Migration ponctuelle sur une vraie base SQLite

Cinq contrôles mesurent la migration ponctuelle, la dépendance
`service_completed_successfully`, les rejeux idempotents avec données
nouvelles, le démarrage à froid et le démarrage refusé, chacun dans son projet
jetable.
Le refus de démarrage exige que app reste créée, pas qu'elle démarre puis plante.
Les volumes d'essai sont retirés ; la base apprenante reste jusqu'au nettoyage.
SQLite est installé lors de la construction de l'image de banc depuis Alpine épinglée.
