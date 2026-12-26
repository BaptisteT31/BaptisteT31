# Six idées à l'essai

Page de test : le profil en ligne n'a pas changé. Les textes dans les images sont en anglais, comme sur le profil.

## 1. La coupe qui s'anime

Boucle de 16 secondes : le relevé LiDAR, la journée de soleil, puis les batteries qui se vident vers le réseau. Si le visiteur a demandé moins d'animations dans son système, il voit la version fixe actuelle.

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="../assets/section-dark.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="../assets/section-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/section-dark.svg">
  <img alt="Animated section A-A' of the site, in five steps: prospect, survey, design, simulate, cost." src="assets/section-light.svg" width="100%">
</picture>

## 2. Le terrain en 3D

C'est le site du plan. Fais-le tourner à la souris, zoome à la molette.

```stl
```

## 3. La centrale en direct

Production estimée d'une centrale fictive de 5 MWc, calculée avec la vraie météo du jour. Sur cette page, c'est une photo prise au moment du test. Si tu la gardes, elle se mettra à jour plusieurs fois par jour.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/plant-dark.svg">
  <img alt="Estimated output today of a fictional 5 MWp solar plant near Toulouse, from live weather data." src="assets/plant-light.svg" width="100%">
</picture>

## 4. L'année en parc solaire

Un panneau par jour, plus haut quand la journée a été chargée. Il remplacerait le soleil actuel.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/park-dark.svg">
  <img alt="The year as a solar farm: one panel per day, taller on busy days." src="assets/park-light.svg" width="100%">
</picture>

## 5. Le jeu

Chaque visiteur pose un panneau sur une case libre 🟩. Un arbre fait de l'ombre à la case juste au nord et divise sa production par deux. Quand la parcelle est pleine, une nouvelle s'ouvre.

**Les coups affichés sont des exemples, et les liens n'ont pas encore d'effet :** GitHub ne réagit aux issues que si le jeu est sur la branche principale.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/game-dark.svg">
  <img alt="Shared solar parcel seen from above, with panels, trees and free cells." src="assets/game-light.svg" width="100%">
</picture>

<!-- game -->
| | A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+A1&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🟦 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+C1&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🟦 | 🌳 | 🟦 | 🟦 | 🌳 | 🌳 | 🟦 |
| **2** | 🟦 | 🟦 | 🟦 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+D2&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🟦 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+F2&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🌳 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+H2&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+I2&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🟦 |
| **3** | 🟦 | 🟦 | 🟦 | 🟦 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+E3&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+F3&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+G3&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+H3&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🌳 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+J3&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) |
| **4** | 🟦 | 🌳 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+C4&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+D4&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+E4&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+F4&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🌳 | 🟦 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+I4&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+J4&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) |
| **5** | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+A5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+B5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+C5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+D5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+E5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+F5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | 🟦 | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+H5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+I5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) | [🟩](https://github.com/BaptisteT31/BaptisteT31/issues/new?title=solar%3A+J5&body=Press+Create+to+install+your+panel.+The+board+updates+in+about+a+minute.) |
<!-- /game -->

## 6. Les projets en mouvement

Vraies captures de TerraDynamics et d'Elite Plinko. Il manque LibreStory, qui ne tourne que sous Windows.

| [TerraDynamics](https://github.com/BaptisteT31/TerraDynamics) | [Elite Plinko](https://baptistet31.github.io/Elite-Plinko/) |
|---|---|
| <img alt="TerraDynamics: rotating globe of air temperature, from 2070 to 2100" src="assets/terradynamics.webp" width="100%"> | <img alt="Elite Plinko: coins falling through the pegs of the board" src="assets/elite-plinko.webp" width="100%"> |
