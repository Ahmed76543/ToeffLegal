// Estimated from Yamaha reference images by the Blender author. Linear RGB, metalness, roughness, clearcoat, coat roughness.
export const paints={
 "Midnight Cyan": {
  "cowl": [
   0.03752,
   0.03408,
   0.03802,
   0.5,
   0.45,
   0.68,
   0.12
  ],
  "fairing": [
   0.0015,
   0.0015,
   0.0015,
   0,
   0.35,
   1,
   0
  ],
  "graphite": [
   0.07576,
   0.07036,
   0.07726,
   0.6,
   0.42,
   1,
   0.02
  ],
  "lettering": [
   0.73791,
   0.76052,
   0.77582,
   0,
   0.45,
   0,
   0.05
  ],
  "model_print": [
   0.27468,
   0.28315,
   0.36131,
   0.2,
   0.4,
   0,
   0.05
  ],
  "rim": [
   0.07595,
   0.77626,
   0.68697,
   0,
   0.38,
   0,
   0.15
  ],
  "stripe": [
   0.02245,
   0.33469,
   0.29629,
   0,
   0.3,
   0.15,
   0.08
  ]
 },
 "Icon Blue": {
  "cowl": [
   0.03178,
   0.03032,
   0.04652,
   0.15,
   0.6,
   0.1,
   0.35
  ],
  "fairing": [
   0.04975,
   0.04432,
   0.06324,
   0.25,
   0.48,
   0.15,
   0.35
  ],
  "graphite": [
   0.00506,
   0.01815,
   0.46655,
   0.75,
   0.42,
   1.0,
   0.02
  ],
  "lettering": [
   0.0242,
   0.0595,
   0.5776,
   0.0,
   0.45,
   0,
   0.05
  ],
  "model_print": [
   0.0369,
   0.4397,
   1.0,
   0,
   0.4,
   0,
   0.05
  ],
  "rim": [
   0.01612,
   0.01406,
   0.42705,
   0.0,
   0.38,
   0.0,
   0.15
  ],
  "stripe": [
   0.01098,
   0.36185,
   0.95,
   0.0,
   0.3,
   0.15,
   0.08
  ]
 },
 "Tech Black": {
  "cowl": [
   0.0015,
   0.0015,
   0.0015,
   0.75,
   0.42,
   0.68,
   0.12
  ],
  "fairing": [
   0.0015,
   0.0015,
   0.0015,
   0.0,
   0.35,
   0.8,
   0.12
  ],
  "graphite": [
   0.00164,
   0.0015,
   0.00152,
   0.75,
   0.42,
   0.55,
   0.14
  ],
  "lettering": [
   0.7379,
   0.7605,
   0.7758,
   0.0,
   0.45,
   0,
   0.05
  ],
  "model_print": [
   0.2016,
   0.2016,
   0.2086,
   0.2,
   0.4,
   0,
   0.05
  ],
  "rim": [
   0.03031,
   0.02725,
   0.02837,
   0.0,
   0.38,
   0.0,
   0.15
  ],
  "stripe": [
   0.08128,
   0.07537,
   0.07358,
   0.0,
   0.3,
   0.15,
   0.08
  ]
 }
}

export function paintBike(root,name){
  const palette=paints[name]||paints['Midnight Cyan']
  // The factory export has flat nodes. Ignore the nested accessory group.
  for(const node of root.children){
    const m=node.material
    if(!m||!Object.hasOwn(palette,m.name))continue
    const [r,g,b,metal,rough,coat,coatRough]=palette[m.name]
    m.color.setRGB(r,g,b)
    m.metalness=metal
    m.roughness=rough
    m.clearcoat=coat
    m.clearcoatRoughness=coatRough
  }
}
