import matplotlib.pyplot as plt
import numpy as np

duree_maintien = 3000
duree_freinage = 4200


duree = np.array([250* i for i in  range (13)])

ratio = duree / duree_maintien

progression = duree / duree_freinage

# Vitesse modérée : entre ~1,2 et 3,2 tours selon le maintien.
nombre_tours = (-0.7 + 2.5 **( (ratio)*1.2))
easing = 1 - (1 - 0.5 * progression) ** 4


plt.figure()
plt.plot(duree, nombre_tours, label = "nb de tour")
plt.plot(duree, easing, label = "easing")
plt.xlabel("duree maintien (ms)")
plt.ylabel("nb de tours")
plt.grid()
plt.show()
