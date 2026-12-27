# Motion Spec: host toast highlight

Surface: the toast element inside the host page.

Effect: the toast rises and fades in with a soft spring, scaling from 0.96 to 1 while the ink colour follows the host theme variables so light, dim, and black surfaces stay readable.

Notes: keep the wrapper isolated with pointer-events none and remove it afterwards. Implementation details are deferred to the coding step and the exact values are FIXME.
