# -*- coding: utf-8 -*-
"""
Boitier logger GPS / vario - carte support D v2.1 (44 x 47 mm)
Script parametrique pour Rhino / Grasshopper (RhinoCommon).  Version 2.

Fonctionne :
  - dans un composant Grasshopper "Python 3 Script" (Rhino 8) ou "GhPython" (Rhino 7, IronPython) ;
  - ou lance directement dans Rhino (ScriptEditor / RunPythonScript) : les corps sont alors ajoutes
    au document sur des calques LOGGER::PETG_base, LOGGER::TPU_base, etc.

GRASSHOPPER
  Entrees (toutes facultatives) : ajoute au composant une entree portant EXACTEMENT le nom d'un
  parametre de PARAMS ci-dessous (ex. "wall_thickness", "lip_interference") et branche-y un slider.
  Une entree non branchee garde la valeur par defaut.
  Sorties a creer sur le composant :
      PETG_base, TPU_base, PETG_lid, TPU_lid, CLEAR, TPU_parts, PETG_parts, REF, log

REPERE
  Origine = coin haut-gauche de la carte support vu de dessus (comme sur la fiche) ;
  x vers la droite, y de la fiche vers l'USB-C. Dans Rhino : X = x, Y = -y (meme vue de dessus que
  la fiche), Z = 0 sur la face DESSUS de la carte support. Cotes en mm.

IMPRESSION
  - Coque basse : fond sur le plateau.  Couvercle : face exterieure sur le plateau (le disque TPU du
    bouton est imprime en premier).
  - Bouchon USB : piece plate, face exterieure de la collerette sur le plateau (le bouchon et la
    goupille d'ancrage pointent vers le haut). Il est dessine en position montee : couche-le.
  - Anneaux d'event : a plat.
"""

# ----------------------------------------------------------------------------------------------
# PARAMETRES (valeurs par defaut)
# ----------------------------------------------------------------------------------------------
PARAMS = dict(
    # --- carte support et empilement ---
    board_width=44.0, board_length=47.0, board_thickness=0.8,
    height_below_board=6.55,      # shield + fiche JST sous la carte
    gap_below_board=0.3,
    gps_height=6.0,               # hauteur reelle du GPS (reference de collision)
    height_above_board=8.2,       # GPS BE-220 (6,0) + 2,2 : cadre ferme autour de l'ouverture USB, jupe au-dessus du surmoulage
    gap_above_board=0.4,
    board_to_wall_gap=0.3,
    # nervures d'ecrasement (demi-cylindres verticaux) au niveau de la carte : saillie depuis la paroi
    crush_rib_long=0.4,           # bords longs (gauche/droite) : 0,1 de serrage par cote
    crush_rib_short=0.2,          # bord oppose a l'USB : 0,1 de jeu, rattrape par les butees cote USB
    crush_rib_radius=0.6,
    crush_rib_y=(8.0, 38.0), crush_rib_x=(8.0, 36.0),
    usb_stop_x=(4.0, 15.0), usb_stop_width=1.6, usb_stop_interference=0.1,   # butees cote USB (bord de carte)
    # fourreau de la prise USB-C (piece PETG separee) : epouse la partie qui depasse de la carte,
    # appuye sur le fond, sur la paroi cote USB, sur la paroi droite et sous le couvercle
    usb_sleeve=True,
    usb_shell_width=9.0, usb_shell_height=3.3, usb_sleeve_fit=0.1,   # boitier metal de la prise (a mesurer)
    usb_sleeve_lip=0.4,           # levres haute/basse du fourreau, au ras du cadre de l'ouverture
    usb_sleeve_block=2.4,         # bloc plein sous l'ouverture : ferme l'espace au-dessus de la carte microSD (dessus a z -5,6)
    usb_sleeve_plate=0.9,         # epaisseur devant le bord de carte (le surmoulage du cable s'arrete a 0,3 de la prise)
    # --- parois ---
    wall_thickness=2.8,           # 2,8 : joint TPU + encoche de levier sans entamer le joint
    floor_thickness=1.6,
    lid_thickness=1.6,
    corner_radius=3.0,            # rayon exterieur des coins verticaux
    bottom_chamfer=1.0,           # chanfrein 45 deg de l'arete exterieure du fond
    top_chamfer=0.6,              # chanfrein 45 deg de l'arete exterieure du couvercle (<= 0,6 : au-dela il mord sur l'ancrage de la levre)
    # --- bout USB : prise USB-C et carte microSD ---
    usb_center_x=34.1, usb_center_z=2.6,
    usb_protrusion=0.8,           # depassement de la prise au-dela du bord de carte (A MESURER)
    usb_opening_width=13.0, usb_opening_height=7.3,   # passe un surmoulage de cable generique <= 12,5 x 6,8
    usb_opening_open_top=False,   # ouverture ouverte jusqu'au plan de joint : joint, jupe et anneau piezo coupes localement
    sd_protrusion=3.0,            # depassement de la carte microSD (A MESURER)
    sd_gap=0.5,
    # le bout USB du boitier est plat sur toute la hauteur : il est cale sur le plus long des deux
    # (carte microSD). La prise USB-C est donc en retrait : il faut un cable a surmoulage fin.
    # --- joint : rainure TPU (coque basse) + levre TPU (couvercle) ---
    groove_slot_width=0.6, groove_slot_depth=0.7,   # rainure etroite : >= 0,45 mm de PETG de chaque cote (buse 0,4)
    groove_side_thickness=0.45,   # flancs TPU de la rainure
    groove_anchor_width=1.8, groove_anchor_height=0.3,   # joint remonte : place pour des crochets plus profonds   # bourrelet TPU pris sous le PETG
    groove_chamfer=0.3,           # chanfrein d'entree, cote exterieur
    lip_thickness=0.8, lip_length=0.6,      # 2 passes de buse 0,4 ; face interieure alignee sur la rainure (0,6), serrage sur le flanc exterieur
    lip_interference=0.2,         # serrage de la levre contre le flanc exterieur
    lip_neck_width=0.8, lip_neck_height=0.4,
    lip_anchor_width=1.2, lip_anchor_height=0.6,
    # --- jupe de centrage et clips ---
    # Chaque clip est un troncon HORIZONTAL de la jupe, detache du couvercle par une fente et tenu a
    # ses deux bouts. Il flechit dans le plan des couches (couvercle imprime a plat, a l'envers) :
    # les filaments travaillent en longueur, pas les liaisons entre couches.
    skirt_thickness=1.1, skirt_gap=0.15, skirt_height=3.5,   # jupe plus epaisse et plus basse : bas a z 5,1 (TinyS3 4,2, GPS 6,0 a x>=1)
    skirt_gusset_width=3.5, skirt_gusset_height=2.4,   # pied de jupe en biseau cote interieur (hors poutres de clips) ; 2,4 : reste au-dessus du GPS
    gusset_min_length=3.0,
    clip_positions=(('right', 12.5), ('right', 35.0), ('left', 36.5), ('usb', 14.0), ('far', 19.0, 1.3, 6.2, 0.9),
                    ('left', 14.3, 1.3, 6.2, 0.9, 5.0, 18.0)),  # cote, position, [epaisseur de poutre, z bas, saillie, longueur du crochet, longueur de poutre] ; z 6,2 : au-dessus du GPS (z 6,0)
    clip_beam_length=20.0, clip_slot=0.4,   # fente = 2 couches de 0,2 : la poutre ne se soude pas au couvercle
    clip_beam_thickness=1.3,      # poutre epaissie vers l'interieur ; deformation 3,3 % (crochet souple) a ~8 % (crochet rigide)
    clip_hook_length=7.0, clip_hook_depth=1.0,    # engagement dans la paroi = 1,0 - skirt_gap = 0,85
    clip_lead_in_angle=35.0,      # face d'entree, degres depuis l'horizontale (plus grand = fermeture plus douce, crochet plus haut)
    clip_release_angle=20.0,      # face de retenue, degres depuis l'horizontale (plus grand = s'ouvre plus facilement)
    clip_recess_gap=0.1,
    base_entry_chamfer=0.4,       # chanfrein d'entree de la jupe sur l'arete interieure du haut de la coque
    clip_seat_tolerance=0.3,      # encoche plus haute : le crochet s'accroche meme si le joint TPU ne s'ecrase pas a fond
    # --- encoche de levier (ouverture a l'ongle ou au mediator), cote oppose a l'USB ---
    pry_notch_x=12.0, pry_notch_width=10.0,
    pry_notch_lid_depth=0.6, pry_notch_lid_height=0.38,   # limites : bourrelet TPU de la levre (z +0,4, a 0,5 de la face)
    pry_notch_base_depth=0.2, pry_notch_base_height=0.8,   # garde >= 0,45 mm de PETG devant le joint
    # --- bouton (SW1) ---
    button_x=34.8, button_y=7.6,
    # membrane TPU prisonniere : face visible O15 entouree d'une levre PETG, collerette TPU O17
    # prise en sandwich entre cette levre (dessus) et le PETG du couvercle (dessous)
    button_flex_diameter=13.0,    # face TPU visible = zone qui flechit (13 : bord a y 1,1, la jupe reste continue dessous)
    button_tpu_thickness=0.6,     # epaisseur de la membrane
    button_lip_thickness=0.4,     # levre PETG au-dessus de la collerette TPU
    button_flange_diameter=15.0,  # collerette TPU (<= 17 : au-dela elle mord sur l'ancrage du joint)
    button_flange_inner_diameter=11.0,
    button_flange_thickness=0.4,
    switch_height=1.5, plunger_gap=0.0,   # poussoir au contact du bouton (0,2 = course morte trop grande a l'usage)
    button_bump_diameter=4.0, button_bump_height=0.0,   # relief de reperage : 0 = aucun (il demanderait des supports)
    # poussoir PETG verrouille dans la membrane : tete O8 prise entre la membrane et une bague TPU
    plunger_diameter=5.0,
    plunger_head_diameter=8.0, plunger_head_thickness=0.4,
    retainer_ring_diameter=10.0, retainer_ring_thickness=0.4,
    # --- events (dessus et dessous, face a face) ---
    vent_x=12.0, vent_y=41.0,
    vent_bore_diameter=6.2, vent_boss_wall=1.15, vent_boss_depth=2.2,
    vent_hole_diameter=4.0,
    grid_bar_width=0.45, grid_bar_gap=0.45, grid_layer_height=0.4,   # barres et vides >= 1 ligne de buse 0,4
    vent_ring_outer_diameter=6.4, vent_ring_inner_diameter=3.5, vent_ring_height=2.0,
    # --- LED et piezo ---
    led_x=34.38, led_y=30.08,                 # LED RGB de la TinyS3[D] (reference)
    led_window_x=34.38, led_window_y=28.0,    # fenetre decalee de 2 mm vers le bouton pour laisser la place au piezo
    led_window_diameter=7.8,          # reduite : le disque et la plaque du piezo ne la cachent pas
    piezo_x=34.1, piezo_y=39.5, piezo_diameter=15.0,   # place pour la plaque carree entre fenetre LED, jupe et fourreau USB
    piezo_ring_width=1.2, piezo_ring_height=1.0, piezo_hole_diameter=1.8,   # siege : appui sur le bord laiton, chambre de 1 mm
    piezo_seat_outer_diameter=15.8,   # siege annulaire (le disque est centre par les 4 colonnes)
    piezo_disc_thickness=0.15,    # epaisseur du laiton au bord (a mesurer) = profondeur du logement du disque
    piezo_retainer_thickness=1.2, # plaque carree de maintien (PETG, piece separee), hors du fourreau USB
    piezo_plate_half=7.4,         # demi-cote de la plaque
    piezo_column_radius=8.6, piezo_column_diameter=2.0,   # 4 colonnes aux coins (centrent le disque a 0,1 pres)
    piezo_stake_diameter=1.2, piezo_stake_extra=0.6,      # tetons (3 passes de buse) ; 0,6 depassent sous la plaque pour la tete ecrasee au fer
    piezo_stake_hole=1.7, piezo_stake_countersink=0.0,    # 0,25 de jeu au rayon (trous imprimes plus petits) ; pas de fraisage (paroi trop fine)
    piezo_wire_slot=3.0, piezo_wire_angle=180.0,   # passage des fils : vers le centre du boitier (0 deg = contre le clip droit)
    # --- appuis de la carte ---
    post_diameter=2.5, post_positions=((2.2, 40.5), (22.6, 40.5)),
    ledge_width=0.9,
    # appuis de la carte : bouts TPU portes par des blocs pleins qui descendent du couvercle
    pin_positions=((0.75, 0.35, 'x'), (42.85, 0.4, 'x'), (43.6, 23.75, 'y'), (0.35, 25.0, 'y'),
                   (43.6, 46.0, 'y', 1.7), (34.3, 0.4, 'x')),   # bouts TPU : x, y, direction, [longueur]
    # blocs pleins relies au couvercle et a la jupe : (x0, y0, x1, y1, z bas)
    hold_blocks=((-0.14, -0.14, 5.0, 0.9, 0.6), (-0.14, -0.14, 0.9, 5.0, 0.6), (-0.14, -0.14, 5.0, 5.0, 6.2),   # angle GPS
                 (31.0, -0.14, 44.14, 0.9, 0.6), (43.1, -0.14, 44.14, 2.3, 0.6), (40.5, -0.14, 44.14, 2.3, 4.5),   # bord et angle du bouton
                 (43.1, 22.6, 44.14, 24.9, 0.6), (41.0, 22.6, 44.14, 24.9, 4.6),   # droite, entre les deux clips
                 (-0.14, 23.6, 4.0, 26.4, 0.6),                                    # gauche, entre GPS et Fermion
                 (43.1, 45.1, 44.14, 46.9, 0.6), (42.0, 45.1, 44.14, 46.9, 4.6),   # angle USB
                 (-0.14, 46.8, 3.7, 50.34, 6.2)),                                  # angle gauche cote USB
    pin_tip_height=0.8,           # bout TPU des murets
    pin_preload=0.2,              # ecrasement du bout TPU sur la carte (maintien vertical sans jeu)
    pin_length=2.5, pin_width=1.0,   # 1,0 : le muret a droite passe a 0,1 mm de la TinyS3
    # --- bouchon USB (piece plate) ---
    cap_interference=-0.1,        # serrage du bouchon dans l'ouverture (par cote ; negatif = jeu)
    cap_flange_clearance=0.1,     # jeu supplementaire collerette/languette/laniere dans la poche (bouchon seul)
    # le bouchon est creux (parois souples) et depasse a l'interieur de la paroi, avec des crans
    # a 45 deg sur les cotes gauche/droit et dessous (pas dessus : jupe du couvercle)
    cap_shell=1.2,                # epaisseur des parois du bouchon creux
    cap_solid_depth=2.0,          # bouchon plein sur 2 mm depuis la face (liaison solide avec la collerette)
    cap_inner_length=1.4,         # depassement du bouchon au-dela de la face interieure de la paroi
    cap_bottom_barb=False,        # pas de cran dessous : place pour la levre basse du fourreau USB
    cap_barb=0.4,                 # saillie des crans
    cap_seal_height=0.2, cap_seal_width=0.4,   # bourrelet sur le tour du bouchon : 0,1 de serrage (0 = supprime)
    cap_inner_top_z=6.1,          # haut de la partie interieure (jupe du couvercle coupee au droit de l'ouverture)
    cap_flange_margin=0.9,        # debord de la collerette autour de l'ouverture
    cap_flange_thickness=1.0,     # = profondeur de la poche : le bouchon affleure la face
    cap_pocket_gap=0.15,          # jeu autour du bouchon dans sa poche
    cap_tab_width=2.5,
    cap_tab_overhang=1.5,         # la languette depasse de cette valeur au-dela du coin du boitier
    tether_width=2.4, tether_length=4.0,   # laniere, dans le plan de la collerette
    # goupille TPU au bout de la laniere : traverse la paroi et se bloque a l'interieur par une tete
    # conique (45 deg, imprimable a plat sans support)
    anchor_hole_diameter=4.0,     # trou traversant
    anchor_pin_diameter=4.1,      # 0,1 de serrage dans le trou
    anchor_head_diameter=4.8,     # tete qui passe en force et retient de l'interieur
    anchor_tip_length=1.0, anchor_tip_diameter=2.8,
    anchor_bore_diameter=1.6,     # goupille creuse : la tete se comprime pour passer
    anchor_center_z=1.5,          # tete sous la jupe du couvercle (z 4,3), au-dessus du bord de carte
    # --- base de fixation (piece PETG separee) : rails en V dans les flancs de la coque + languette ---
    # le boitier entre par le cote USB de la base, bout oppose a l'USB en premier, jusqu'a la butee
    mount=True,                   # False = coque sans rainures ni encoches, pas de base
    mount_style='tilt',           # 'tilt' = bascule (becs cote USB, languette en bout) ; 'slide' = rails lateraux
    # --- base a bascule (mount_style='tilt') ---
    tilt_hook_depth=1.6, tilt_hook_z=-5.4, tilt_hook_clearance=0.25, tilt_hooks_x=((1.5, 17.5), (27.5, 43.5)),
    tilt_flank_top_z=-1.2, tilt_flank_draft=1.2, tilt_usb_wall_z=-2.6,      # hauteur du cadre ; cote USB plus bas pour la prise
    tilt_latch_root=5.0, tilt_latch_end=47.4, tilt_latch_thickness=3.6, tilt_latch_top_z=3.0,
    tilt_tooth_x=(25.0, 41.0), tilt_tooth_depth=1.6, tilt_tooth_gap=0.4,    # gap : jeu sous la dent (plus grand = clique plus facilement)
    tilt_pad_x=34.0, tilt_scoop=4.2, # appui du doigt : talus a 45 deg entre le boitier et la languette
    # --- commun, et base a rails (mount_style='slide') ---
    mount_groove_depth=2.0, mount_groove_z=-5.0, mount_groove_end=43.0,   # rainures a 45 deg, fermees cote USB
    mount_gap=0.25,               # jeu lateral boitier / base
    mount_rail_clearance=0.3,     # jeu entre levre et rainure (plus grand = glisse mieux)
    mount_floor=3.0, mount_flank_bottom=6.5, mount_flank_top=4.5, mount_top_z=-2.2, mount_corner_radius=6.0,
    mount_latch_root=27.0, mount_latch_thickness=3.0, mount_latch_tooth=1.8, mount_latch_slit=0.6,
    mount_notch_y0=46.2, mount_notch_y1=50.2,       # encoche de la coque
    mount_strap_y=19.0, mount_strap_width=11.0, mount_strap_depth=1.2,   # passage dessous pour une bande de 10 mm
    mount_cord_hole=2.6,          # dragonne
    # --- batterie (reference) ---
    battery_length=32.0, battery_width=20.0, battery_thickness=6.0,
    # blocs pleins sur le fond qui calent la batterie : (x0, y0, x1, y1), hauteur depuis le fond
    battery_blocks=((2.0, 34.0, 20.0, 36.3), (21.5, 14.0, 23.5, 30.0)), battery_block_height=4.2,
)


# ----------------------------------------------------------------------------------------------
# MOTEURS GEOMETRIQUES
# ----------------------------------------------------------------------------------------------
class RhinoGeometry(object):
    """RhinoCommon. Repere fiche -> Rhino : X = x, Y = -y."""

    def __init__(self, tolerance=0.001):
        import Rhino.Geometry as rg
        self.rg = rg
        self.tolerance = tolerance
        self.messages = []

    def _point(self, x, y, z):
        return self.rg.Point3d(x, -y, z)

    def _outward(self, brep):
        if brep is not None and brep.SolidOrientation == self.rg.BrepSolidOrientation.Inward:
            brep.Flip()
        return brep

    def box(self, x0, y0, z0, x1, y1, z1):
        rg = self.rg
        bbox = rg.BoundingBox(self._point(min(x0, x1), max(y0, y1), min(z0, z1)),
                              self._point(max(x0, x1), min(y0, y1), max(z0, z1)))
        return self._outward(rg.Box(bbox).ToBrep())

    def cylinder(self, center_x, center_y, z0, z1, diameter):
        rg = self.rg
        plane = rg.Plane(self._point(center_x, center_y, min(z0, z1)), rg.Vector3d.ZAxis)
        return self._outward(rg.Cylinder(rg.Circle(plane, diameter / 2.0), abs(z1 - z0)).ToBrep(True, True))

    def prism(self, profile, axis, a0, a1):
        """Prisme : profil 2D extrude le long de l'axe. axis='y' : profil (x, z) de y=a0 a y=a1 ;
        axis='x' : profil (y, z) de x=a0 a x=a1 (repere fiche)."""
        rg = self.rg
        pts = []
        for u, z in list(profile) + [profile[0]]:
            if axis == 'y':
                pts.append(self._point(u, a0, z))
            elif axis == 'x':
                pts.append(self._point(a0, u, z))
            else:                                   # 'z' : profil (x, y)
                pts.append(self._point(u, z, a0))
        outline = rg.PolylineCurve(pts)
        if axis == 'y':
            vec = rg.Vector3d(0, -(a1 - a0), 0)
        elif axis == 'x':
            vec = rg.Vector3d(a1 - a0, 0, 0)
        else:
            vec = rg.Vector3d(0, 0, a1 - a0)
        surface = rg.Surface.CreateExtrusion(outline, vec)
        return self._outward(surface.ToBrep().CapPlanarHoles(self.tolerance))

    def cone(self, center_x, center_y, z0, z1, diameter0, diameter1):
        """Tronc de cone d'axe z : diametre0 a z0, diametre1 a z1."""
        from System.Collections.Generic import List
        rg = self.rg
        curves = List[rg.Curve]()
        for z, d in ((z0, diameter0), (z1, diameter1)):
            curves.Add(rg.Circle(rg.Plane(self._point(center_x, center_y, z), rg.Vector3d.ZAxis), d / 2.0).ToNurbsCurve())
        lofts = rg.Brep.CreateFromLoft(curves, rg.Point3d.Unset, rg.Point3d.Unset, rg.LoftType.Straight, False)
        return self._outward(lofts[0].CapPlanarHoles(self.tolerance))

    def cone_y(self, center_x, center_z, y0, y1, diameter0, diameter1):
        """Tronc de cone d'axe y : diametre0 a y0, diametre1 a y1."""
        from System.Collections.Generic import List
        rg = self.rg
        curves = List[rg.Curve]()
        for y, d in ((y0, diameter0), (y1, diameter1)):
            curves.Add(rg.Circle(rg.Plane(self._point(center_x, y, center_z), rg.Vector3d(0, -1, 0)), d / 2.0).ToNurbsCurve())
        lofts = rg.Brep.CreateFromLoft(curves, rg.Point3d.Unset, rg.Point3d.Unset, rg.LoftType.Straight, False)
        return self._outward(lofts[0].CapPlanarHoles(self.tolerance))

    def cylinder_y(self, center_x, center_z, y0, y1, diameter):
        """Cylindre d'axe y (trou horizontal dans une paroi)."""
        rg = self.rg
        start = self._point(center_x, min(y0, y1), center_z)
        plane = rg.Plane(start, rg.Vector3d(0, -1, 0))
        return self._outward(rg.Cylinder(rg.Circle(plane, diameter / 2.0), abs(y1 - y0)).ToBrep(True, True))

    def _rounded_rect_curve(self, x0, y0, x1, y1, radius, z):
        import math
        rg = self.rg
        radius = max(0.05, min(radius, (x1 - x0) / 2.0 - 0.01, (y1 - y0) / 2.0 - 0.01))
        X0, X1, Y0, Y1, r = x0, x1, -y1, -y0, radius
        s = math.sqrt(0.5)
        P = rg.Point3d
        outline = rg.PolyCurve()
        outline.Append(rg.Line(P(X0 + r, Y0, z), P(X1 - r, Y0, z)))
        outline.Append(rg.Arc(P(X1 - r, Y0, z), P(X1 - r + r * s, Y0 + r - r * s, z), P(X1, Y0 + r, z)))
        outline.Append(rg.Line(P(X1, Y0 + r, z), P(X1, Y1 - r, z)))
        outline.Append(rg.Arc(P(X1, Y1 - r, z), P(X1 - r + r * s, Y1 - r + r * s, z), P(X1 - r, Y1, z)))
        outline.Append(rg.Line(P(X1 - r, Y1, z), P(X0 + r, Y1, z)))
        outline.Append(rg.Arc(P(X0 + r, Y1, z), P(X0 + r - r * s, Y1 - r + r * s, z), P(X0, Y1 - r, z)))
        outline.Append(rg.Line(P(X0, Y1 - r, z), P(X0, Y0 + r, z)))
        outline.Append(rg.Arc(P(X0, Y0 + r, z), P(X0 + r - r * s, Y0 + r - r * s, z), P(X0 + r, Y0, z)))
        return outline

    def rounded_box(self, x0, y0, x1, y1, radius, z0, z1):
        rg = self.rg
        outline = self._rounded_rect_curve(x0, y0, x1, y1, radius, z0)
        surface = rg.Surface.CreateExtrusion(outline, rg.Vector3d(0, 0, z1 - z0))
        return self._outward(surface.ToBrep().CapPlanarHoles(self.tolerance))

    def rounded_loft(self, x0, y0, x1, y1, radius, sections):
        """Solide reglé entre des rectangles arrondis : sections = [(z, retrait), ...] (chanfreins)."""
        from System.Collections.Generic import List
        rg = self.rg
        curves = List[rg.Curve]()
        for z, inset in sections:
            curves.Add(self._rounded_rect_curve(x0 + inset, y0 + inset, x1 - inset, y1 - inset, radius - inset, z))
        lofts = rg.Brep.CreateFromLoft(curves, rg.Point3d.Unset, rg.Point3d.Unset, rg.LoftType.Straight, False)
        if lofts is None or len(lofts) == 0:
            self.messages.append('loft echoue : chanfreins ignores')
            return self.rounded_box(x0, y0, x1, y1, radius, sections[0][0], sections[-1][0])
        return self._outward(lofts[0].CapPlanarHoles(self.tolerance))

    def _net_list(self, breps):
        from System.Collections.Generic import List
        net_list = List[self.rg.Brep]()
        for brep in flatten(breps):
            net_list.Add(brep)
        return net_list

    def union(self, breps, label=''):
        breps = flatten(breps)
        if len(breps) <= 1:
            return breps[0] if breps else None
        result = self.rg.Brep.CreateBooleanUnion(self._net_list(breps), self.tolerance)
        if result is not None and len(result) > 0:
            return result[0] if len(result) == 1 else list(result)
        # repli : unions deux a deux
        merged, left_apart = breps[0], []
        for brep in breps[1:]:
            pair = self.rg.Brep.CreateBooleanUnion(self._net_list([merged, brep]), self.tolerance)
            if pair is not None and len(pair) == 1:
                merged = pair[0]
            else:
                left_apart.append(brep)
        if left_apart:
            self.messages.append('union partielle (%d corps laisses separes) : %s' % (len(left_apart), label))
            return [merged] + left_apart
        return merged

    def difference(self, target, cutters, label=''):
        cutters = flatten(cutters)
        if target is None or not cutters:
            return target
        result = self.rg.Brep.CreateBooleanDifference(self._net_list([target]), self._net_list(cutters), self.tolerance)
        if result is None or len(result) == 0:
            self.messages.append('difference echouee : ' + label)
            return target
        return result[0] if len(result) == 1 else list(result)

    def intersection(self, first, second, label=''):
        result = self.rg.Brep.CreateBooleanIntersection(self._net_list([first]), self._net_list([second]), self.tolerance)
        if result is None or len(result) == 0:
            self.messages.append('intersection echouee : ' + label)
            return None
        return result[0] if len(result) == 1 else list(result)


class CadQueryGeometry(object):
    """CadQuery (tests hors Rhino). Meme convention : Y = -y."""

    def __init__(self):
        import cadquery as cq
        self.cq = cq
        self.messages = []

    def box(self, x0, y0, z0, x1, y1, z1):
        cq = self.cq
        X0, X1 = sorted((x0, x1)); Y0, Y1 = sorted((-y0, -y1)); Z0, Z1 = sorted((z0, z1))
        return cq.Solid.makeBox(X1 - X0, Y1 - Y0, Z1 - Z0, cq.Vector(X0, Y0, Z0))

    def cylinder(self, center_x, center_y, z0, z1, diameter):
        cq = self.cq
        return cq.Solid.makeCylinder(diameter / 2.0, abs(z1 - z0), cq.Vector(center_x, -center_y, min(z0, z1)))

    def prism(self, profile, axis, a0, a1):
        cq = self.cq
        if axis == 'y':
            pts = [cq.Vector(u, -a0, z) for u, z in profile]
            vec = cq.Vector(0, -(a1 - a0), 0)
        elif axis == 'x':
            pts = [cq.Vector(a0, -u, z) for u, z in profile]
            vec = cq.Vector(a1 - a0, 0, 0)
        else:
            pts = [cq.Vector(u, -v, a0) for u, v in profile]
            vec = cq.Vector(0, 0, a1 - a0)
        face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
        return cq.Solid.extrudeLinear(face, vec)

    def cone(self, center_x, center_y, z0, z1, diameter0, diameter1):
        cq = self.cq
        return cq.Solid.makeCone(diameter0 / 2.0, diameter1 / 2.0, z1 - z0, cq.Vector(center_x, -center_y, z0))

    def cone_y(self, center_x, center_z, y0, y1, diameter0, diameter1):
        cq = self.cq
        direction = cq.Vector(0, -1 if y1 > y0 else 1, 0)
        return cq.Solid.makeCone(diameter0 / 2.0, diameter1 / 2.0, abs(y1 - y0), cq.Vector(center_x, -y0, center_z), direction)

    def cylinder_y(self, center_x, center_z, y0, y1, diameter):
        cq = self.cq
        return cq.Solid.makeCylinder(diameter / 2.0, abs(y1 - y0), cq.Vector(center_x, -min(y0, y1), center_z),
                                     cq.Vector(0, -1, 0))

    def rounded_box(self, x0, y0, x1, y1, radius, z0, z1):
        cq = self.cq
        radius = max(0.05, min(radius, (x1 - x0) / 2.0 - 0.01, (y1 - y0) / 2.0 - 0.01))
        wp = (cq.Workplane('XY').workplane(offset=z0).center((x0 + x1) / 2.0, -(y0 + y1) / 2.0)
              .rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges('|Z').fillet(radius))
        return wp.val()

    def rounded_loft(self, x0, y0, x1, y1, radius, sections):
        cq = self.cq
        wires = []
        for z, inset in sections:
            w, h = (x1 - x0) - 2 * inset, (y1 - y0) - 2 * inset
            r = max(0.05, min(radius - inset, w / 2.0 - 0.01, h / 2.0 - 0.01))
            face = (cq.Workplane('XY').workplane(offset=z).center((x0 + x1) / 2.0, -(y0 + y1) / 2.0)
                    .rect(w, h).extrude(0.1).edges('|Z').fillet(r).faces('<Z').val())
            wires.append(face.outerWire())
        return cq.Solid.makeLoft(wires, True)

    def union(self, breps, label=''):
        breps = flatten(breps)
        if not breps:
            return None
        merged = breps[0]
        for solid in breps[1:]:
            merged = merged.fuse(solid)
        return merged.clean()

    def difference(self, target, cutters, label=''):
        cutters = flatten(cutters)
        if target is None or not cutters:
            return target
        result = target
        for cutter in cutters:
            result = result.cut(cutter)
        return result.clean()

    def intersection(self, first, second, label=''):
        return first.intersect(second).clean()


def flatten(items):
    out = []
    for item in (items if isinstance(items, (list, tuple)) else [items]):
        if isinstance(item, (list, tuple)):
            out.extend(flatten(item))
        elif item is not None:
            out.append(item)
    return out


# ----------------------------------------------------------------------------------------------
# GEOMETRIE DU BOITIER
# ----------------------------------------------------------------------------------------------
def build_enclosure(geo, p):
    board_w, board_l = p['board_width'], p['board_length']
    wall = p['wall_thickness']
    gap = p['board_to_wall_gap']

    # --- altitudes (z = 0 sur la face dessus de la carte) ---
    z_floor_inner = -p['board_thickness'] - p['gap_below_board'] - p['height_below_board']
    z_floor_outer = z_floor_inner - p['floor_thickness']
    z_split = p['height_above_board'] + p['gap_above_board']      # face interieure du couvercle = plan de joint
    z_top = z_split + p['lid_thickness']

    # --- contour interieur (repere fiche) ---
    inner_x0, inner_y0, inner_x1 = -gap, -gap, board_w + gap
    inner_y1 = board_l + max(p['usb_protrusion'] + 0.2, p['sd_protrusion'] + p['sd_gap'])   # bout USB
    inner_radius = max(0.5, p['corner_radius'] - wall)
    outer_face_usb = inner_y1 + wall                                # face exterieure du bout USB
    usb_recess = outer_face_usb - (board_l + p['usb_protrusion'])   # retrait de la prise USB-C

    def wall_band(offset_in, offset_out, z0, z1):
        """Anneau suivant la paroi, entre deux decalages (positif = vers l'exterieur) du contour interieur."""
        # vers l'interieur, le rayon des coins ne peut pas devenir negatif : on le borne (coin quasi vif),
        # sans toucher au decalage (sinon la bande est plus mince que demande)
        outer = geo.rounded_box(inner_x0 - offset_out, inner_y0 - offset_out, inner_x1 + offset_out,
                                inner_y1 + offset_out, max(0.1, inner_radius + offset_out), z0, z1)
        inner = geo.rounded_box(inner_x0 - offset_in, inner_y0 - offset_in, inner_x1 + offset_in,
                                inner_y1 + offset_in, max(0.05, inner_radius + offset_in), z0 - 0.01, z1 + 0.01)
        return geo.difference(outer, [inner], 'wall band')

    # ======================= COQUE BASSE (PETG) =======================
    chamfer_b = p['bottom_chamfer']
    base = geo.rounded_loft(inner_x0 - wall, inner_y0 - wall, inner_x1 + wall, outer_face_usb, inner_radius + wall,
                            [(z_floor_outer, chamfer_b), (z_floor_outer + chamfer_b, 0.0), (z_split, 0.0)])
    cavity = geo.rounded_box(inner_x0, inner_y0, inner_x1, inner_y1, inner_radius, z_floor_inner, z_split + 1.0)
    # chanfrein d'entree 45 deg sur l'arete interieure du haut de la coque (guide la jupe, pas de bavure)
    ce = p['base_entry_chamfer']
    if ce > 0:
        cavity = geo.union([cavity, geo.rounded_loft(inner_x0, inner_y0, inner_x1, inner_y1, inner_radius,
                                                     [(z_split - ce - 0.01, 0.01), (z_split + 0.01, -ce - 0.01)])],
                           'entry chamfer')

    usb_x, usb_z = p['usb_center_x'], p['usb_center_z']
    open_w, open_h = p['usb_opening_width'], p['usb_opening_height']
    open_top = p['usb_opening_open_top']
    usb_open_z1 = z_split + 0.01 if open_top else usb_z + open_h / 2
    usb_opening = geo.box(usb_x - open_w / 2, board_l, usb_z - open_h / 2,
                          usb_x + open_w / 2, outer_face_usb + 5, usb_open_z1)
    # passage du surmoulage du cable a l'interieur (jusqu'a 0,3 mm de la prise) : coupe dans le couvercle
    lid_cut_w = open_w / 2 + max(0.0, p['cap_barb'] - p['cap_interference']) + 0.3   # + crans du bouchon
    usb_lid_cut = geo.box(usb_x - lid_cut_w, board_l + p['usb_protrusion'] + 0.3, usb_z - open_h / 2,
                          usb_x + lid_cut_w, outer_face_usb + 1, z_split - 0.01)
    flange = p['cap_flange_margin']
    # trou borgne de la goupille d'ancrage du bouchon (paroi exterieure, a gauche de l'ouverture)
    anchor_x = usb_x - open_w / 2 - flange - p['tether_length'] - p['tether_width'] / 2
    anchor_z = p['anchor_center_z']
    flange_t = p['cap_flange_thickness']
    pocket_floor = outer_face_usb - flange_t                        # fond de la poche du bouchon
    anchor_hole = geo.cylinder_y(anchor_x, anchor_z, inner_y1 - 0.1, pocket_floor + 0.1, p['anchor_hole_diameter'])

    # rainure du joint : le vide dans le PETG = volume TPU complet
    wall_mid = wall / 2.0
    groove_tpu_w = p['groove_slot_width'] + 2 * p['groove_side_thickness']
    z_slot_bottom = z_split - p['groove_slot_depth']
    z_anchor_bottom = z_slot_bottom - p['groove_anchor_height']
    groove_cut = wall_band(wall_mid - groove_tpu_w / 2, wall_mid + groove_tpu_w / 2, z_slot_bottom, z_split + 0.01)
    groove_anchor = wall_band(wall_mid - p['groove_anchor_width'] / 2, wall_mid + p['groove_anchor_width'] / 2,
                              z_anchor_bottom, z_slot_bottom + 0.01)
    groove_body = wall_band(wall_mid - groove_tpu_w / 2, wall_mid + groove_tpu_w / 2, z_slot_bottom, z_split)

    # logements des clips dans la face interieure de la paroi (sous le bourrelet du joint)
    clip_specs = clip_geometry(p, inner_x0, inner_x1, inner_y0, inner_y1, z_split)
    clip_recesses = []
    for spec in clip_specs:
        depth = spec['depth'] - p['skirt_gap'] + p['clip_recess_gap']
        z_r0 = spec['z0'] - p['clip_recess_gap']
        z_r1 = min(spec['z1'] + 0.05 + p['clip_seat_tolerance'], z_anchor_bottom - 0.02)
        half = spec['hook_len'] / 2 + 0.3
        if spec['axis'] == 'y':          # cote gauche / droit : crochet vers -x / +x
            u0, u1 = sorted((spec['wall_face'] - spec['sign'] * 0.01, spec['wall_face'] + spec['sign'] * depth))
            clip_recesses.append(geo.box(u0, spec['center'] - half, z_r0, u1, spec['center'] + half, z_r1))
        else:                            # bout USB : crochet vers +y
            u0, u1 = sorted((spec['wall_face'] - spec['sign'] * 0.01, spec['wall_face'] + spec['sign'] * depth))
            clip_recesses.append(geo.box(spec['center'] - half, u0, z_r0, spec['center'] + half, u1, z_r1))
    # encoche de levier, cote coque basse (bord superieur exterieur)
    notch_x0 = p['pry_notch_x'] - p['pry_notch_width'] / 2
    notch_x1 = p['pry_notch_x'] + p['pry_notch_width'] / 2
    outer_face_far = inner_y0 - wall
    pry_notch_base = geo.box(notch_x0, outer_face_far - 1.0, z_split - p['pry_notch_base_height'],
                             notch_x1, outer_face_far + p['pry_notch_base_depth'], z_split + 0.1)

    # poche du bouchon USB dans la face : collerette + laniere + languette affleurent la face.
    # Le haut de la collerette s'arrete sous le bourrelet du joint ; au-dessus, c'est le bouchon
    # lui-meme qui ferme l'ouverture, a fleur de face.
    side_face_x = inner_x1 + wall
    flange_x0, flange_x1 = usb_x - open_w / 2 - flange, usb_x + open_w / 2 + flange
    flange_z0 = usb_z - open_h / 2 - flange
    flange_z1 = min(usb_z + open_h / 2 + flange, z_anchor_bottom - 0.3 - p['cap_pocket_gap'])
    tab_z0, tab_z1 = usb_z - p['cap_tab_width'] / 2, usb_z + p['cap_tab_width'] / 2
    pg = p['cap_pocket_gap']
    pocket_cut_y0, pocket_cut_y1 = pocket_floor, outer_face_usb + 1.0
    cap_pocket = [
        geo.box(flange_x0 - pg, pocket_cut_y0, flange_z0 - pg, flange_x1 + pg, pocket_cut_y1, flange_z1 + pg),
        geo.box(anchor_x, pocket_cut_y0, anchor_z - p['tether_width'] / 2 - pg, flange_x0, pocket_cut_y1,
                anchor_z + p['tether_width'] / 2 + pg),
        geo.cylinder_y(anchor_x, anchor_z, pocket_cut_y0, pocket_cut_y1, p['anchor_pin_diameter'] + 1.4 + 2 * pg),
        geo.box(flange_x1 - 0.1, pocket_cut_y0, tab_z0 - pg, side_face_x + p['cap_tab_overhang'] + 2, pocket_cut_y1, tab_z1 + pg),
    ]

    vent_x, vent_y = p['vent_x'], p['vent_y']
    vent_hole_bottom = geo.cylinder(vent_x, vent_y, z_floor_outer - 0.1, z_floor_inner + 0.1, p['vent_hole_diameter'])

    base = geo.difference(base, [cavity, usb_opening, anchor_hole] + cap_pocket + [
                                 groove_cut, groove_anchor, vent_hole_bottom, pry_notch_base] + clip_recesses, 'lower shell')

    # appuis de la carte : rebords le long des bords libres + plots
    z_board_bottom = -p['board_thickness']
    ledge = p['ledge_width']
    supports = [
        geo.box(inner_x0 - 0.2, inner_y0 + 1.0, z_floor_inner - 0.1, inner_x0 + ledge + 0.3, board_l - 2.0, z_board_bottom),
        geo.box(inner_x1 - ledge - 0.3, inner_y0 + 1.0, z_floor_inner - 0.1, inner_x1 + 0.2, board_l - 2.0, z_board_bottom),
        geo.box(inner_x0 + 1.0, inner_y0 - 0.2, z_floor_inner - 0.1, 21.0, inner_y0 + ledge + 0.3, z_board_bottom),  # hors zone JST
    ]
    for (post_x, post_y) in p['post_positions']:
        supports.append(geo.cylinder(post_x, post_y, z_floor_inner - 0.1, z_board_bottom, p['post_diameter']))
    if p['mount'] and p['mount_style'] == 'tilt':      # matiere derriere les encoches (rien derriere le fourreau USB)
        tx0, tx1 = p['tilt_tooth_x']
        hx0, hx1 = p['tilt_hooks_x'][0]
        supports += [geo.box(tx0 - 1.0, inner_y0 - 0.2, z_floor_inner - 0.1, tx1 + 1.0, inner_y0 + 0.9, z_board_bottom - 0.8),
                     geo.box(hx0 - 0.5, inner_y1 - 1.7, z_floor_inner - 0.1, hx1 + 0.5, inner_y1 + 0.2, p['tilt_hook_z'] + 2.8)]
    elif p['mount']:      # matiere derriere les rainures et l'encoche de la languette
        supports += [geo.box(inner_x0 - 0.2, inner_y0 - 0.2, z_floor_inner - 0.1, inner_x0 + ledge + 0.29, inner_y0 + 1.1, z_board_bottom - 0.02),
                     geo.box(inner_x1 - ledge - 0.29, inner_y0 - 0.2, z_floor_inner - 0.1, inner_x1 + 0.2, inner_y0 + 1.1, z_board_bottom - 0.02),
                     geo.box(inner_x0 - 0.2, board_l - 2.1, z_floor_inner - 0.1, 2.6, inner_y1 + 0.2, z_board_bottom - 0.02)]
    for (bx0, by0, bx1, by1) in p['battery_blocks']:
        supports.append(geo.box(bx0, by0, z_floor_inner - 0.1, bx1, by1, z_floor_inner + p['battery_block_height']))
    # nervures d'ecrasement : demi-cylindres sur les parois, chanfrein d'entree en haut
    rr = p['crush_rib_radius']
    zr0, zr1 = z_board_bottom - 0.6, 0.8
    def crush_rib(cx, cy, h):
        return [geo.cylinder(cx, cy, zr0, zr1 - 0.5 + 0.01, 2 * rr),
                geo.cone(cx, cy, zr1 - 0.5, zr1, 2 * rr, max(0.1, 2 * (rr - h)))]
    for ry in p['crush_rib_y']:
        supports += crush_rib(inner_x0 + p['crush_rib_long'] - rr, ry, p['crush_rib_long'])
        supports += crush_rib(inner_x1 - p['crush_rib_long'] + rr, ry, p['crush_rib_long'])
    for rx in p['crush_rib_x']:
        supports += crush_rib(rx, inner_y0 + p['crush_rib_short'] - rr, p['crush_rib_short'])
    # butees cote USB : du fond jusqu'au-dessus de la carte, contre le bord de carte (chanfrein d'entree)
    y_stop = board_l - p['usb_stop_interference']
    for sx in p['usb_stop_x']:
        hw = p['usb_stop_width'] / 2
        supports.append(geo.prism([(y_stop, z_floor_inner - 0.1), (y_stop, 0.0), (y_stop + 0.5, 0.5),
                                   (inner_y1 + 0.2, 0.5), (inner_y1 + 0.2, z_floor_inner - 0.1)], 'x', sx - hw, sx + hw))
    if p['usb_sleeve']:
        # appui lateral du fourreau (cote gauche), sous la tete de la goupille du bouchon
        supports.append(geo.box(24.05, board_l + 0.3, z_floor_inner - 0.1, 24.65, inner_y1 + 0.2, -1.0))

    boss_d = p['vent_bore_diameter'] + 2 * p['vent_boss_wall']
    vent_boss_bottom = geo.difference(
        geo.cylinder(vent_x, vent_y, z_floor_inner - 0.1, z_floor_inner + p['vent_boss_depth'], boss_d),
        [geo.cylinder(vent_x, vent_y, z_floor_inner - 0.2, z_floor_inner + p['vent_boss_depth'] + 0.1, p['vent_bore_diameter'])],
        'bottom vent boss')
    vent_grid_bottom = vent_grid(geo, p, vent_x, vent_y, z_floor_outer, z_floor_inner)
    base = geo.union([base, vent_boss_bottom, vent_grid_bottom] + supports, 'lower shell + supports')
    if p['mount'] and p['mount_style'] == 'tilt':
        hd, hz, yu_ = p['tilt_hook_depth'], p['tilt_hook_z'], outer_face_usb
        hh, yf_ = hd + 0.3, inner_y0 - wall
        tx0, tx1 = p['tilt_tooth_x']
        td = p['tilt_tooth_depth'] + p['mount_gap']
        z_ledge = z_floor_outer + 1.95                       # fond plat de l'encoche : c'est lui qui retient le boitier
        notches = [geo.prism([(yu_ + 0.5, hz - hh - 0.5), (yu_ + 0.5, hz + hh + 0.5), (yu_ - hd, hz + 0.3), (yu_ - hd, hz - 0.3)],
                             'x', a - 0.4, b + 0.4) for (a, b) in p['tilt_hooks_x']]
        notches.append(geo.prism([(yf_ - 0.5, z_ledge), (yf_ + td, z_ledge), (yf_ + td, z_ledge + 3.2), (yf_ - 0.5, z_ledge + 3.7 + td)],
                                 'x', tx0 - 0.4, tx1 + 0.4))
        base = geo.difference(base, notches, 'mount notches')
    elif p['mount']:
        gd, gz, ge = p['mount_groove_depth'], p['mount_groove_z'], p['mount_groove_end']
        h0, xl_, xr_ = gd + 0.3, inner_x0 - wall, inner_x1 + wall
        y_open = inner_y0 - wall - 1.0
        base = geo.difference(base, [
            geo.prism([(xl_ - 0.5, gz - h0 - 0.5), (xl_ + gd, gz - 0.3), (xl_ + gd, gz + 0.3), (xl_ - 0.5, gz + h0 + 0.5)], 'y', y_open, ge),
            geo.prism([(xr_ + 0.5, gz - h0 - 0.5), (xr_ + 0.5, gz + h0 + 0.5), (xr_ - gd, gz + 0.3), (xr_ - gd, gz - 0.3)], 'y', y_open, ge),
            geo.box(xl_ - 0.5, p['mount_notch_y0'], gz - 2.6, xl_ + p['mount_latch_tooth'] + 0.3, p['mount_notch_y1'], p['mount_top_z'] + 0.3)],
            'mount grooves')

    tpu_base = geo.difference(
        geo.union([groove_body, groove_anchor], 'groove'),
        [wall_band(wall_mid - p['groove_slot_width'] / 2, wall_mid + p['groove_slot_width'] / 2, z_slot_bottom, z_split + 0.1),
         wall_band(wall_mid - p['groove_slot_width'] / 2, wall_mid + p['groove_slot_width'] / 2 + p['groove_chamfer'],
                   z_split - p['groove_chamfer'], z_split + 0.1),
         usb_opening],
        'groove slot')

    # ======================= COUVERCLE (PETG) =======================
    chamfer_t = p['top_chamfer']
    lid = geo.rounded_loft(inner_x0 - wall, inner_y0 - wall, inner_x1 + wall, outer_face_usb, inner_radius + wall,
                           [(z_split, 0.0), (z_top - chamfer_t, 0.0), (z_top, chamfer_t)])

    skirt_in = -p['skirt_gap'] - p['skirt_thickness']
    skirt_out = -p['skirt_gap']
    skirt = wall_band(skirt_in, skirt_out, z_split - p['skirt_height'], z_split + 0.01)
    # jupe continue sous le bouton (la zone souple, O 13, s'arrete avant la face interieure de la jupe)
    button_x, button_y = p['button_x'], p['button_y']
    # jupe degagee au bout USB : surmoulage du cable et crans du bouchon
    usb_nw = p['usb_opening_width'] / 2 + max(0.0, p['cap_barb'] - p['cap_interference']) + 0.3
    skirt = geo.difference(skirt, [geo.box(p['usb_center_x'] - usb_nw, inner_y1 - 3.0, z_split - p['skirt_height'] - 0.1,
                                           p['usb_center_x'] + usb_nw, inner_y1 + 0.5,
                                           p['usb_center_z'] + p['usb_opening_height'] / 2 + 0.5)], 'skirt / usb')
    # clips : fente sous chaque poutre (la poutre ne tient plus qu'a ses deux bouts) + crochet
    clip_slots, clip_hooks, beam_stiffeners = [], [], []
    z_skirt0 = z_split - p['skirt_height']
    for spec in clip_specs:
        z_beam0 = spec['z0']
        beam_t = max(spec['beam_t'] or p['clip_beam_thickness'], p['skirt_thickness'])
        L = spec['beam_len']
        zs0 = z_split - p['clip_slot']
        sgn = spec['sign']
        if z_beam0 > z_skirt0 + 0.01:       # poutre relevee : on retire la jupe dessous
            u0, u1 = sorted((spec['beam_face'] + sgn * 0.1, spec['beam_face'] - sgn * (beam_t + 0.1)))
            lo, hi = spec['center'] - L / 2, spec['center'] + L / 2
            if spec['axis'] == 'y':
                clip_slots.append(geo.box(u0, lo, z_skirt0 - 0.1, u1, hi, z_beam0))
            else:
                clip_slots.append(geo.box(lo, u0, z_skirt0 - 0.1, hi, u1, z_beam0))
        if spec['axis'] == 'y':
            u0, u1 = sorted((spec['beam_face'] + sgn * 0.1, spec['beam_face'] - sgn * (beam_t + 0.1)))
            clip_slots.append(geo.box(u0, spec['center'] - L / 2, zs0, u1, spec['center'] + L / 2, z_split + 0.1))
            if beam_t > p['skirt_thickness']:
                a0, a1 = sorted((spec['beam_face'] - sgn * (p['skirt_thickness'] - 0.01), spec['beam_face'] - sgn * beam_t))
                beam_stiffeners.append(geo.box(a0, spec['center'] - L / 2, z_beam0, a1, spec['center'] + L / 2, z_split + 0.01))
        else:
            u0, u1 = sorted((spec['beam_face'] + sgn * 0.1, spec['beam_face'] - sgn * (beam_t + 0.1)))
            clip_slots.append(geo.box(spec['center'] - L / 2, u0, zs0, spec['center'] + L / 2, u1, z_split + 0.1))
            if beam_t > p['skirt_thickness']:
                a0, a1 = sorted((spec['beam_face'] - sgn * (p['skirt_thickness'] - 0.01), spec['beam_face'] - sgn * beam_t))
                beam_stiffeners.append(geo.box(spec['center'] - L / 2, a0, z_beam0, spec['center'] + L / 2, a1, z_split + 0.01))
        clip_hooks.append(geo.prism(spec['hook_profile'], spec['axis'],
                                    spec['center'] - spec['hook_len'] / 2, spec['center'] + spec['hook_len'] / 2))
    skirt = geo.difference(geo.union([skirt] + beam_stiffeners, 'clip stiffeners'), clip_slots, 'clip slots')
    # pied de jupe : biseau triangulaire contre le couvercle (surface de liaison x4), sauf sur les poutres
    gw, gh = p['skirt_gusset_width'], p['skirt_gusset_height']
    if gw > 0 and gh > 0:
        f_in = p['skirt_gap'] + p['skirt_thickness'] - 0.01          # face interieure de la jupe (recouvrement)
        zg0, zg1 = z_split - gh, z_split + 0.01
        xl, xr = inner_x0 + f_in, inner_x1 - f_in
        yf, yu = inner_y0 + f_in, inner_y1 - f_in
        m = 1.5                                                     # hors des coins
        # troncons entre les clips ; ceux de moins de gusset_min_length seraient des lamelles : supprimes
        def segments(side, lo, hi):
            spans = sorted((spec['center'] - spec['beam_len'] / 2 - 0.5, spec['center'] + spec['beam_len'] / 2 + 0.5)
                           for entry, spec in zip(p['clip_positions'], clip_specs) if entry[0] == side)
            out, start = [], lo
            for (c0, c1) in spans + [(hi, hi)]:
                if min(c0, hi) - start >= p['gusset_min_length']:
                    out.append((start, min(c0, hi)))
                start = max(start, c1)
            return out
        gussets = []
        for side, profile, axis, lo, hi in (
                ('left', [(xl, zg0), (xl, zg1), (xl + gw, zg1)], 'y', yf + m, yu - m),
                ('right', [(xr, zg0), (xr, zg1), (xr - gw, zg1)], 'y', yf + m, yu - m),
                ('far', [(yf, zg0), (yf, zg1), (yf + gw, zg1)], 'x', xl + m, xr - m),
                ('usb', [(yu, zg0), (yu, zg1), (yu - gw, zg1)], 'x', xl + m, 24.4)):      # a droite : fourreau USB
            gussets += [geo.prism(profile, axis, a, b) for (a, b) in segments(side, lo, hi)]
        common = [geo.cylinder(button_x, button_y, zg0 - 0.1, zg1 + 0.1, p['button_flex_diameter'] + 1.0),
                  geo.box(24.4, board_l - 2.0, zg0 - 0.1, inner_x1 + 1, inner_y1 + 0.5, zg1 + 0.1),   # fourreau USB
                  geo.box(p['usb_center_x'] - usb_nw, inner_y1 - 6.0, zg0 - 0.1,
                          p['usb_center_x'] + usb_nw, inner_y1 + 0.5, zg1 + 0.1)]
        for g in gussets:
            g = geo.difference(g, common, 'skirt gusset')
            if g is not None:
                skirt = geo.union([skirt, g], 'skirt gusset')
    # encoche de levier, cote couvercle (bord inferieur exterieur)
    pry_notch_lid = geo.box(notch_x0, outer_face_far - 1.0, z_split - 0.1,
                            notch_x1, outer_face_far + p['pry_notch_lid_depth'], z_split + p['pry_notch_lid_height'])

    # levre TPU, decalee vers l'exterieur pour appuyer sur le flanc exterieur de la rainure
    lip_mid = wall_mid + p['groove_slot_width'] / 2 - p['lip_thickness'] / 2 + p['lip_interference']
    lip = wall_band(lip_mid - p['lip_thickness'] / 2, lip_mid + p['lip_thickness'] / 2, z_split - p['lip_length'], z_split)
    lip_neck = wall_band(lip_mid - p['lip_neck_width'] / 2, lip_mid + p['lip_neck_width'] / 2,
                         z_split - 0.01, z_split + p['lip_neck_height'] + 0.01)
    lip_anchor = wall_band(lip_mid - p['lip_anchor_width'] / 2, lip_mid + p['lip_anchor_width'] / 2,
                           z_split + p['lip_neck_height'], z_split + p['lip_neck_height'] + p['lip_anchor_height'])

    # bouton : disque TPU affleurant + poussoir PETG pose dessus
    # --- bouton ---
    # membrane : face O15 (epaisseur 0,6) + collerette annulaire O13-O17 juste sous la levre PETG
    z_membrane_bottom = z_top - p['button_tpu_thickness']
    z_flange_top = z_top - p['button_lip_thickness']
    z_flange_bottom = z_flange_top - p['button_flange_thickness']
    button_face = geo.cylinder(button_x, button_y, z_membrane_bottom, z_top, p['button_flex_diameter'])
    button_flange = geo.difference(
        geo.cylinder(button_x, button_y, z_flange_bottom, z_flange_top, p['button_flange_diameter']),
        [geo.cylinder(button_x, button_y, z_flange_bottom - 0.1, z_flange_top + 0.1, p['button_flange_inner_diameter'])],
        'button flange')
    button_bump = (geo.cylinder(button_x, button_y, z_top - 0.01, z_top + p['button_bump_height'], p['button_bump_diameter'])
                   if p['button_bump_height'] > 0 else None)
    button_cut = [geo.cylinder(button_x, button_y, z_membrane_bottom, z_top + 0.1, p['button_flex_diameter']),
                  geo.cylinder(button_x, button_y, z_flange_bottom, z_flange_top, p['button_flange_diameter'])]
    button_flex_zone = geo.cylinder(button_x, button_y, z_split - 0.1, z_membrane_bottom + 0.01, p['button_flex_diameter'])
    # poussoir : tete prise en sandwich entre la membrane et une bague TPU (verrouillage mecanique,
    # le collage TPU/PETG n'est plus indispensable). Imprime couvercle a l'envers : membrane, tete,
    # bague, puis tige : chaque couche repose sur la precedente.
    z_plunger_bottom = p['switch_height'] + p['plunger_gap']
    z_head_top = z_membrane_bottom
    z_head_bottom = z_head_top - p['plunger_head_thickness']
    z_ring_bottom = z_head_bottom - p['retainer_ring_thickness']
    plunger = geo.union([
        geo.cylinder(button_x, button_y, z_plunger_bottom, z_head_bottom + 0.01, p['plunger_diameter']),
        geo.cylinder(button_x, button_y, z_head_bottom, z_head_top, p['plunger_head_diameter']),
    ], 'plunger')
    retainer_ring = geo.difference(
        geo.cylinder(button_x, button_y, z_ring_bottom, z_membrane_bottom + 0.01, p['retainer_ring_diameter']),
        [geo.cylinder(button_x, button_y, z_ring_bottom - 0.1, z_head_bottom + 0.1, p['plunger_diameter']),
         geo.cylinder(button_x, button_y, z_head_bottom, z_head_top + 0.1, p['plunger_head_diameter'])],
        'retainer ring')

    vent_hole_top = geo.cylinder(vent_x, vent_y, z_split - 0.1, z_top + 0.1, p['vent_hole_diameter'])
    vent_boss_top = geo.difference(
        geo.cylinder(vent_x, vent_y, z_split - p['vent_boss_depth'], z_split + 0.1, boss_d),
        [geo.cylinder(vent_x, vent_y, z_split - p['vent_boss_depth'] - 0.1, z_split + 0.2, p['vent_bore_diameter'])],
        'top vent boss')
    vent_grid_top = vent_grid(geo, p, vent_x, vent_y, z_split, z_top)

    led_window_hole = geo.cylinder(p['led_window_x'], p['led_window_y'], z_split - 0.1, z_top + 0.1, p['led_window_diameter'])
    pzx, pzy = p['piezo_x'], p['piezo_y']
    z_seat = z_split - p['piezo_ring_height']                     # face d'appui du disque
    z_collar = z_seat - p['piezo_disc_thickness']                 # bas de la collerette = dessus de la bague
    piezo_inner_d = p['piezo_diameter'] - 2 * p['piezo_ring_width']
    piezo_ring = geo.difference(
        geo.cylinder(pzx, pzy, z_seat, z_split + 0.1, p['piezo_seat_outer_diameter']),
        [geo.cylinder(pzx, pzy, z_seat - 0.1, z_split + 0.2, piezo_inner_d)], 'piezo ring')
    # 4 colonnes aux coins de la plaque carree, avec teton a ecraser au fer
    dco = p['piezo_column_radius'] / 2 ** 0.5
    piezo_corners = [(pzx + sx * dco, pzy + sy * dco) for sx in (-1, 1) for sy in (-1, 1)]
    z_stake0 = z_collar - p['piezo_retainer_thickness'] - p['piezo_stake_extra']
    for (cx_, cy_) in piezo_corners:
        piezo_ring = geo.union([piezo_ring,
                                geo.cylinder(cx_, cy_, z_collar, z_split + 0.1, p['piezo_column_diameter']),
                                geo.cylinder(cx_, cy_, z_stake0, z_collar + 0.01, p['piezo_stake_diameter'])], 'piezo column')
    piezo_sound_hole = geo.cylinder(p['piezo_x'], p['piezo_y'], z_split - 0.1, z_top + 0.1, p['piezo_hole_diameter'])
    hold_down_pins, pin_tips = [], []
    for pin in p['pin_positions']:
        pin_x, pin_y = pin[0], pin[1]
        along = pin[2] if len(pin) > 2 else 'x'
        plen = pin[3] if len(pin) > 3 else p['pin_length']
        hl = plen / 2 if along == 'x' else p['pin_width'] / 2
        hw = p['pin_width'] / 2 if along == 'x' else plen / 2
        # le muret ne depasse jamais la face exterieure de la jupe (jeu skirt_gap avec la paroi)
        sg = p['skirt_gap']
        x0, x1 = max(pin_x - hl, inner_x0 + sg), min(pin_x + hl, inner_x1 - sg)
        y0, y1 = max(pin_y - hw, inner_y0 + sg), min(pin_y + hw, inner_y1 - sg)
        pin_tips.append(geo.box(x0, y0, -p['pin_preload'], x1, y1, p['pin_tip_height'] - p['pin_preload']))
    for (bx0, by0, bx1, by1, bz0) in p['hold_blocks']:
        hold_down_pins.append(geo.box(bx0, by0, bz0, bx1, by1, z_split + 0.1))

    lid = geo.union([lid, skirt, vent_boss_top, piezo_ring] + clip_hooks + hold_down_pins, 'lid')
    if open_top:
        lid = geo.difference(lid, [usb_lid_cut], 'usb plug clearance')
    lid = geo.difference(lid, button_cut + [pry_notch_lid, button_flex_zone, vent_hole_top, led_window_hole, piezo_sound_hole,
                               lip_neck, lip_anchor], 'lid holes')
    lid = geo.union([lid, vent_grid_top], 'top vent grid')

    lip_tpu = geo.union([lip, lip_neck, lip_anchor], 'lip')
    if open_top:
        lip_tpu = geo.difference(lip_tpu, [usb_lid_cut], 'lip usb cut')
    tpu_lid = pin_tips + [lip_tpu,
               geo.union([button_face, button_flange, button_bump, retainer_ring], 'button')]
    led_window = geo.cylinder(p['led_window_x'], p['led_window_y'], z_split, z_top, p['led_window_diameter'] - 0.05)

    # ======================= PIECES TPU SEPAREES =======================
    vent_rings = [
        geo.difference(geo.cylinder(vent_x, vent_y, z_split - 0.2 - p['vent_ring_height'], z_split - 0.2, p['vent_ring_outer_diameter']),
                       [geo.cylinder(vent_x, vent_y, z_split - 0.3 - p['vent_ring_height'], z_split - 0.1, p['vent_ring_inner_diameter'])],
                       'top vent ring'),
        geo.difference(geo.cylinder(vent_x, vent_y, z_floor_inner + 0.2, z_floor_inner + 0.2 + p['vent_ring_height'], p['vent_ring_outer_diameter']),
                       [geo.cylinder(vent_x, vent_y, z_floor_inner + 0.1, z_floor_inner + 0.3 + p['vent_ring_height'], p['vent_ring_inner_diameter'])],
                       'bottom vent ring'),
    ]

    # bouchon USB : piece PLATE (collerette + bouchon + laniere + goupille), en position montee.
    # A plat sur le plateau, face exterieure de la collerette en bas : aucune partie en porte-a-faux.
    fit = p['cap_interference']
    # bouchon sur toute l'epaisseur de la paroi ; faces exterieures a fleur de la face du boitier
    # (decalages de 0,02 mm entre pieces : pas de faces coplanaires dans l'union)
    cap_plug = geo.box(usb_x - open_w / 2 - fit, outer_face_usb - wall, usb_z - open_h / 2 - fit,
                       usb_x + open_w / 2 + fit, outer_face_usb - 0.02,
                       (z_split - 0.15) if open_top else usb_z + open_h / 2 + fit)
    cc = p['cap_flange_clearance']
    cap_flange = geo.box(flange_x0 + cc, pocket_floor, flange_z0 + cc, flange_x1 - cc, outer_face_usb, flange_z1 - cc)
    # (languette et laniere 0,02 mm plus minces que la collerette : pas de faces coplanaires)
    cap_tab = geo.box(flange_x1 - 0.5, pocket_floor + 0.02, tab_z0 + cc, side_face_x + p['cap_tab_overhang'],
                      outer_face_usb - 0.02, tab_z1 - cc)
    tether = geo.box(anchor_x, pocket_floor + 0.02, anchor_z - p['tether_width'] / 2 + cc,
                     flange_x0 + 0.5, outer_face_usb - 0.02, anchor_z + p['tether_width'] / 2 - cc)
    tether_end = geo.cylinder_y(anchor_x, anchor_z, pocket_floor + 0.03, outer_face_usb - 0.03, p['anchor_pin_diameter'] + 1.4 - 2 * cc)
    head_rise = (p['anchor_head_diameter'] - p['anchor_pin_diameter']) / 2.0     # cone a 45 deg
    anchor_pin = [
        geo.cylinder_y(anchor_x, anchor_z, inner_y1, pocket_floor + 0.5, p['anchor_pin_diameter']),
        geo.cone_y(anchor_x, anchor_z, inner_y1 + 0.01, inner_y1 - head_rise, p['anchor_pin_diameter'], p['anchor_head_diameter']),
        geo.cone_y(anchor_x, anchor_z, inner_y1 - head_rise + 0.01, inner_y1 - head_rise - p['anchor_tip_length'],
                   p['anchor_head_diameter'], p['anchor_tip_diameter']),
    ]
    # partie interieure du bouchon (au-dela de la paroi) + crans a 45 deg (imprimables : piece a plat,
    # bouchon vers le haut ; face de retenue = porte-a-faux a 45 deg, face d'entree plus douce)
    xl, xr = usb_x - open_w / 2 - fit, usb_x + open_w / 2 + fit
    zb = usb_z - open_h / 2 - fit
    zt_in = p['cap_inner_top_z']
    y_face = inner_y1 - 0.05                       # crans 0,05 mm apres la face interieure
    y_tip = inner_y1 - p['cap_inner_length']
    b = p['cap_barb']
    lead = y_face - b - y_tip                      # longueur de la rampe d'entree
    cap_inner = geo.box(xl, y_tip, zb, xr, inner_y1 + 0.01, zt_in)
    barbs = [
        geo.prism([(xl + 0.3, y_face + 0.01), (xl - b, y_face - b), (xl - b, y_face - b - 0.05), (xl + 0.3, y_tip + 0.01)],
                  'z', zb + 0.01, zt_in - 0.01),
        geo.prism([(xr - 0.3, y_face + 0.01), (xr + b, y_face - b), (xr + b, y_face - b - 0.05), (xr - 0.3, y_tip + 0.01)],
                  'z', zb + 0.01, zt_in - 0.01),
    ]
    if p['cap_bottom_barb']:
        barbs.append(geo.prism([(y_face + 0.01, zb + 0.3), (y_face - b, zb - b), (y_face - b - 0.05, zb - b), (y_tip + 0.01, zb + 0.3)],
                               'x', xl + 0.01, xr - 0.01))
    sh = p['cap_shell']
    cap_hollow = geo.box(xl + sh, y_tip - 0.1, zb + sh, xr - sh, outer_face_usb - p['cap_solid_depth'], zt_in - sh)
    anchor_bore = geo.cylinder_y(anchor_x, anchor_z, inner_y1 - 5, outer_face_usb - p['cap_solid_depth'], p['anchor_bore_diameter'])
    seal = []
    if p['cap_seal_height'] > 0:
        e = p['cap_seal_height']
        seal = [geo.box(xl - e, inner_y1 + 0.1, zb - e, xr + e, inner_y1 + 0.1 + p['cap_seal_width'],
                        usb_z + open_h / 2 + fit + e)]
    usb_cap = geo.union([cap_plug, cap_inner, cap_flange, cap_tab, tether, tether_end] + seal + barbs + anchor_pin, 'usb cap')
    usb_cap = geo.difference(usb_cap, [cap_hollow, anchor_bore], 'usb cap')
    tpu_parts = vent_rings + [usb_cap]

    # ======================= BAGUE DE MAINTIEN DU PIEZO (PETG) =======================
    import math as _m
    a = _m.radians(p['piezo_wire_angle'])
    r_out = p['piezo_seat_outer_diameter'] / 2 + 0.5
    ws = p['piezo_wire_slot'] / 2
    slot_pts = [(pzx - ws * _m.sin(a), pzy + ws * _m.cos(a)), (pzx + ws * _m.sin(a), pzy - ws * _m.cos(a)),
                (pzx + ws * _m.sin(a) + r_out * _m.cos(a), pzy - ws * _m.cos(a) + r_out * _m.sin(a)),
                (pzx - ws * _m.sin(a) + r_out * _m.cos(a), pzy + ws * _m.cos(a) + r_out * _m.sin(a))]
    z_r0 = z_collar - p['piezo_retainer_thickness']
    ph = p['piezo_plate_half']
    plate_cuts = [geo.cylinder(pzx, pzy, z_r0 - 0.1, z_collar + 0.1, piezo_inner_d),
                  geo.prism(slot_pts, 'z', z_r0 - 0.1, z_collar + 0.1)]
    cs = (p['piezo_stake_countersink'] - p['piezo_stake_hole']) / 2       # fraisage a 45 deg cote dessous
    for (cx_, cy_) in piezo_corners:
        plate_cuts.append(geo.cylinder(cx_, cy_, z_r0 - 0.1, z_collar + 0.1, p['piezo_stake_hole']))
        if p['piezo_stake_countersink'] > p['piezo_stake_hole']:
            plate_cuts.append(geo.cone(cx_, cy_, z_r0 - 0.01, z_r0 + cs, p['piezo_stake_countersink'] + 0.02, p['piezo_stake_hole']))
    piezo_retainer = geo.difference(geo.box(pzx - ph, pzy - ph, z_r0, pzx + ph, pzy + ph, z_collar),
                                    plate_cuts, 'piezo plate')

    # ======================= FOURREAU DE LA PRISE USB (PETG) =======================
    petg_parts = []
    if p['usb_sleeve']:
        ux, uz = p['usb_center_x'], p['usb_center_z']
        y_s0 = board_l + 0.05                                    # contre le bord de carte
        y_s1 = y_s0 + p['usb_sleeve_plate']
        hw_ = p['usb_shell_width'] / 2 + p['usb_sleeve_fit']
        hh_ = p['usb_shell_height'] / 2 + p['usb_sleeve_fit']
        z_low, z_high = z_floor_inner + 0.05, z_split - 0.05   # appuis sur le fond et sous le couvercle
        z_mid = z_split - p['skirt_height'] - 0.1                # sous la jupe
        y_skirt_in = inner_y1 - p['skirt_gap'] - p['skirt_thickness']
        z_ob = uz - p['usb_opening_height'] / 2                  # bas de l'ouverture
        z_ot = uz + p['usb_opening_height'] / 2                  # haut de l'ouverture
        lt = p['usb_sleeve_lip']
        lb = max(lt, p['usb_sleeve_block'])
        plate = geo.difference(geo.box(24.7, y_s0, z_ob - lb, 42.9, y_s1, z_ot + lt),
                               [geo.box(ux - hw_, y_s0 - 0.1, uz - hh_, ux + hw_, y_s1 + 0.1, uz + hh_)], 'sleeve hole')
        sleeve = geo.union([plate,
                            geo.box(24.7, y_s0, z_low, 26.9, inner_y1 - 0.1, z_mid),     # pilier gauche bas (contre la paroi USB)
                            geo.box(24.7, y_s0, z_mid - 0.01, 26.3, y_skirt_in - 0.1, z_high),        # pilier gauche haut (place pour la plaque du piezo)
                            geo.box(41.5, y_s0, z_low, inner_x1 - 0.15, inner_y1 - 0.15, z_mid),   # pilier droit bas (parois USB et droite)
                            geo.box(41.9, y_s0, z_mid - 0.01, 42.9, y_skirt_in - 0.1, z_high),
                            # levres haute et basse, au ras du cadre de l'ouverture : tunnel ferme vu de l'exterieur
                            geo.box(26.85, y_s1 - 0.01, z_ot, 41.3, inner_y1 - 0.1, z_ot + lt),
                            geo.box(26.85, y_s1 - 0.01, z_ob - lb, 41.55, inner_y1 - 0.1, z_ob)], 'usb sleeve')
        petg_parts.append(sleeve)
    petg_parts.append(piezo_retainer)
    if p['mount']:
        builder = build_mount_tilt if p['mount_style'] == 'tilt' else build_mount
        petg_parts.append(builder(geo, p, inner_x0 - wall, inner_y0 - wall, inner_x1 + wall, outer_face_usb, z_floor_outer))

    # ======================= REFERENCE : carte et modules =======================
    z_board = -p['board_thickness']
    reference = [
        geo.box(0, 0, z_board, board_w, board_l, 0),                                         # carte support
        geo.box(1, 1, 0, 21, 23, p['gps_height']),                                   # GPS
        geo.box(25.2, 10.7, 0, 42.98, board_l, 4.2),                                         # TinyS3[D]
        geo.box(30.5, board_l - 0.1, 1.0, 37.7, board_l + p['usb_protrusion'], 4.2),         # prise USB-C
        geo.box(0.6, 27.5, 0, 24.6, 46.5, 2.0),                                              # Fermion
        geo.box(32.25, 5.05, 0, 37.35, 10.15, p['switch_height']),                           # SW1
        geo.box(25.2, board_l - 37.84, z_board, 42.98, board_l, z_board - p['height_below_board']),  # shield + JST
        geo.box(28.5, board_l - 2, z_board - 5.6, 39.5, board_l + p['sd_protrusion'], z_board - 4.8),  # carte microSD
        geo.box(1, 1, z_board, 1 + p['battery_width'], 1 + p['battery_length'], z_board - p['battery_thickness']),  # batterie
    ]

    outer_size = (inner_x1 - inner_x0 + 2 * wall, outer_face_usb - inner_y0 + wall, z_top - z_floor_outer, usb_recess)
    return dict(PETG_base=[base], TPU_base=[tpu_base], PETG_lid=[lid, plunger], TPU_lid=tpu_lid,
                CLEAR=[led_window], TPU_parts=tpu_parts, PETG_parts=petg_parts, REF=reference, outer_size=outer_size)


def build_mount(geo, p, bx0, by0, bx1, by1, bz0):
    """Base de fixation, imprimee a plat sans support. (bx0, by0, bx1, by1, bz0) : contour et dessous du boitier."""
    g, fl = p['mount_gap'], p['mount_floor']
    wb, wt = p['mount_flank_bottom'], p['mount_flank_top']
    z_seat, z1 = bz0 - 0.1, p['mount_top_z']
    z0 = z_seat - fl
    xi, xj, yi = bx0 - g, bx1 + g, by0 - g                        # faces interieures : gauche, droite, butee
    y_end = by1 + 0.7
    r = p['mount_corner_radius']
    big = 20.0
    body = geo.rounded_loft(xi - wb, yi - wb, xj + wb, y_end + big, r,
                            [(z0, 0.5), (z0 + 0.5, 0.0), (z1, wb - wt)])
    lr, lt, sl = p['mount_latch_root'], p['mount_latch_thickness'], p['mount_latch_slit']
    pocket = geo.rounded_box(xi, yi, xj, y_end + 2 * big, 2.5, z_seat, z1 + 5)
    sy, sw = p['mount_strap_y'], p['mount_strap_width'] / 2
    vx, vy = p['vent_x'], p['vent_y']
    cuts = [pocket,
            geo.box(xi - wb - 5, y_end, z0 - 5, xj + wb + 5, y_end + 3 * big, z1 + 5),       # bout USB ouvert
            geo.box(xi - wb - 5, lr, z0 - 5, xi + sl, y_end + 5, z1 + 5),                     # place de la languette
            geo.box(xi - wb - 5, sy - sw, z0 - 1, xj + wb + 5, sy + sw, z0 + p['mount_strap_depth']),   # bande
            geo.cylinder(vx, vy, z_seat - 1.2, z_seat + 1, 9.0),                              # air de l'event du fond
            geo.box(vx - 2.2, vy, z_seat - 1.21, vx + 2.2, y_end + 1, z_seat + 1),
            geo.cylinder(xj + 1.6, yi - 1.6, z0 - 1, z1 + 1, p['mount_cord_hole'])]           # dragonne
    body = geo.difference(body, cuts, 'mount')
    # levres en V (45 deg), 0,2 plus bas que la rainure : le boitier ne prend presque pas de jeu vers le haut
    c = p['mount_rail_clearance']
    gd, gz = p['mount_groove_depth'], p['mount_groove_z'] - 0.2
    hb = gd + 0.3 + g - 1.4 * c                                    # demi-hauteur a la face du flanc
    reach = g + gd - c
    ht = max(0.2, hb - reach)
    y0, y1 = by0 + 0.6, p['mount_groove_end'] - 0.4
    lip_r = geo.prism([(xj + 0.3, gz - hb - 0.3), (xj + 0.3, gz + hb + 0.3), (xj - reach, gz + ht), (xj - reach, gz - ht)], 'y', y0, y1)
    lip_l = geo.prism([(xi - 0.3, gz - hb - 0.3), (xi + reach, gz - ht), (xi + reach, gz + ht), (xi - 0.3, gz + hb + 0.3)], 'y', y0, lr - 0.5)
    # languette : barre pleine posee sur le plateau, qui flechit vers l'exterieur ; dent a rampe
    tip = by1 + 3.2
    t0, t1, td = p['mount_notch_y0'] + 0.2, p['mount_notch_y1'] - 0.3, p['mount_latch_tooth']
    arm = geo.box(xi - lt, lr - 1.0, z0, xi, tip, z1)
    tooth = geo.prism([(xi - 0.3, t0), (xi + g + td, t0), (xi + g + td, t0 + 0.8), (xi - 0.3, t1)], 'z', p['mount_groove_z'] - 2.3, z1)
    pad = geo.prism([(xi - lt + 0.3, by1 - 5.5), (xi - lt - 2.0, by1 - 2.5), (xi - lt - 2.0, tip - 0.8), (xi - lt - 1.2, tip), (xi - lt + 0.3, tip)], 'z', z0 + 0.01, z1 - 0.01)
    gusset = geo.prism([(xi - lt + 0.3, lr - 0.3), (xi - lt - 2.0, lr - 0.3), (xi - lt - 2.0, lr), (xi - lt, lr + 2.0), (xi - lt + 0.3, lr + 2.0)],
                       'z', z0 + 0.01, z1 - 0.01)
    return geo.union([body, lip_r, lip_l, arm, tooth, pad, gusset], 'mount')


def build_mount_tilt(geo, p, bx0, by0, bx1, by1, bz0):
    """Base a bascule : deux becs a 45 deg cote USB, languette en bout. Imprimee a plat sans support."""
    g, wb = p['mount_gap'], p['mount_flank_bottom']
    draft, z1, ztop = p['tilt_flank_draft'], p['tilt_flank_top_z'], p['tilt_latch_top_z']
    z_seat = bz0 - 0.1
    z0 = z_seat - p['mount_floor']
    xi, xj, yi, yu = bx0 - g, bx1 + g, by0 - g, by1 + g             # faces interieures : gauche, droite, bout, USB
    rx, tip, lt = p['tilt_latch_root'], p['tilt_latch_end'], p['tilt_latch_thickness']
    guard = tip + 0.6
    r = p['mount_corner_radius']
    hz, hd = p['tilt_hook_z'], p['tilt_hook_depth']
    body = geo.rounded_loft(xi - wb, yi - wb, xj + wb, yu + wb, r, [(z0, 0.5), (z0 + 0.5, 0.0), (z1, draft)])
    sy, sw = p['mount_strap_y'], p['mount_strap_width'] / 2
    vx, vy = p['vent_x'], p['vent_y']
    cuts = [geo.box(xi, yi, z_seat, xj, yu, z1 + 20),
            geo.box(xi + 4, yu - 0.5, p['tilt_usb_wall_z'], xj - 4, yu + wb + 1, z1 + 20),               # place de la prise
            geo.prism([(yu - 0.01, hz + 1.3), (yu - 0.01, z1 + 1), (yu + 2.6, z1 + 1)], 'x', xi, xj),    # place pour basculer
            geo.box(rx, yi - wb - 5, z0 - 1, guard, yi + 0.6, z1 + 20),                                  # place de la languette
            geo.box(xi - wb - 5, sy - sw, z0 - 1, xj + wb + 5, sy + sw, z0 + p['mount_strap_depth']),    # bande
            geo.cylinder(vx, vy, z_seat - 1.2, z_seat + 1, 9.0),                                         # air de l'event du fond
            geo.box(xi - wb - 2, vy - 2.2, z_seat - 1.21, vx, vy + 2.2, z_seat + 1),
            geo.cylinder(xj + 2.9, yu + 2.9, z0 - 1, z1 + 1, p['mount_cord_hole'])]                      # dragonne
    body = geo.difference(body, cuts, 'mount')
    # becs en V (45 deg)
    c = p['tilt_hook_clearance']
    reach, hh, zc = g + hd - c, hd + 0.3 + g - 1.4 * c, hz - 0.15
    hooks = [geo.prism([(yu + 0.3, zc - hh - 0.3), (yu + 0.3, zc + hh), (yu, zc + hh), (yu - reach, zc + 0.25), (yu - reach, zc - 0.25)],
                       'x', a, b) for (a, b) in p['tilt_hooks_x']]
    # angles pleins de part et d'autre de la languette : rien ne peut passer sous son bout
    outline = geo.rounded_box(xi - wb + draft, yi - wb + draft, xj + wb - draft, yu + wb, r - draft, z0 + 1, ztop + 5)
    zc0 = z1 - 0.4
    corner_l = geo.prism([(xi - wb + 0.5, zc0), (rx - 0.3, zc0), (rx - 0.3, ztop), (rx - 1.5, ztop)], 'y', yi - wb - 1, yi)
    corner_r = geo.prism([(xj + wb - 0.5, zc0), (guard, zc0), (guard, ztop), (guard + 1.2, ztop)], 'y', yi - wb - 1, yi)
    corners = [geo.intersection(corner_l, outline, 'mount'), geo.intersection(corner_r, outline, 'mount')]
    # languette : barre pleine posee sur le plateau, flechit vers l'exterieur
    tx0, tx1 = p['tilt_tooth_x']
    td = g + p['tilt_tooth_depth']
    zt = bz0 + 1.95 + p['tilt_tooth_gap']
    px = p['tilt_pad_x']
    yo = yi - wb + 0.5
    arm = geo.union([geo.box(rx - 1.0, yi - lt, z0, tip, yi, ztop),
                     geo.prism([(px - 2.5, yi - lt + 0.3), (px, yo), (tip, yo), (tip, yi - lt + 0.3)], 'z', z0, ztop),
                     geo.prism([(rx - 0.3, yi - lt + 0.3), (rx - 0.3, yo), (rx, yo), (rx + 2.4, yi - lt), (rx + 2.4, yi - lt + 0.3)], 'z', z0, ztop),
                     geo.prism([(yi - 0.3, zt), (yi + td, zt), (yi + td, zt + 0.8), (yi - 0.1, zt + 4.0), (yi - 0.3, zt + 4.0)], 'x', tx0, tx1)], 'mount latch')
    k = p['tilt_scoop']
    arm = geo.difference(arm, [geo.prism([(yi + 0.2, ztop - k - 0.2), (yi + 0.2, ztop + 0.5), (yi - k - 0.5, ztop + 0.5)], 'x', px + 1.0, tip + 1)], 'mount latch')
    return geo.union([body, arm] + hooks + corners, 'mount')


def clip_geometry(p, inner_x0, inner_x1, inner_y0, inner_y1, z_split):
    """Position et profil des crochets. axis = direction de la poutre ('y' : cotes gauche/droit, 'x' : bout USB)."""
    import math
    flat_h = 0.05
    specs = []
    for entry in p['clip_positions']:
        side, center = entry[0], entry[1]
        z0 = entry[3] if len(entry) > 3 else z_split - p['skirt_height']
        d = entry[4] if len(entry) > 4 else p['clip_hook_depth']
        lead_h = d * math.tan(math.radians(p['clip_lead_in_angle']))
        release_h = d * math.tan(math.radians(p['clip_release_angle']))
        z1 = z0 + lead_h + flat_h + release_h
        if side == 'left':
            axis, sign, wall_face = 'y', -1.0, inner_x0
        elif side == 'right':
            axis, sign, wall_face = 'y', 1.0, inner_x1
        elif side == 'far':
            axis, sign, wall_face = 'x', -1.0, inner_y0
        else:
            axis, sign, wall_face = 'x', 1.0, inner_y1
        beam_face = wall_face - sign * p['skirt_gap']        # face exterieure de la jupe
        u = beam_face
        profile = [(u - sign * 0.05, z0), (u, z0), (u + sign * d, z0 + lead_h), (u + sign * d, z0 + lead_h + flat_h),
                   (u, z1), (u - sign * 0.05, z1)]
        specs.append(dict(axis=axis, sign=sign, center=center, wall_face=wall_face, beam_face=beam_face,
                          hook_profile=profile, depth=d, z0=z0, z1=z1, beam_t=entry[2] if len(entry) > 2 else None,
                          hook_len=entry[5] if len(entry) > 5 else p['clip_hook_length'],
                          beam_len=entry[6] if len(entry) > 6 else p['clip_beam_length']))
    return specs


def vent_grid(geo, p, center_x, center_y, z0, z1):
    """Grille croisee : couches alternees 0/90 deg, decalees d'un demi-pas toutes les deux couches."""
    hole_d = p['vent_hole_diameter']
    bar_w = p['grid_bar_width']
    pitch = bar_w + p['grid_bar_gap']
    layer_count = max(1, int(round((z1 - z0) / p['grid_layer_height'])))
    layer_h = (z1 - z0) / layer_count
    bars = []
    bar_count = int(hole_d / pitch) + 3
    half_len = hole_d / 2.0 + 0.4
    for layer in range(layer_count):
        za, zb = z0 + layer * layer_h - 0.01, z0 + (layer + 1) * layer_h + 0.01   # recouvrement entre couches
        shift = (pitch / 2.0) if (layer // 2) % 2 else 0.0
        for i in range(-bar_count, bar_count + 1):
            c = i * pitch + shift
            if abs(c) > hole_d / 2.0 + bar_w:
                continue
            if layer % 2 == 0:
                bars.append(geo.box(center_x + c - bar_w / 2, center_y - half_len, za, center_x + c + bar_w / 2, center_y + half_len, zb))
            else:
                bars.append(geo.box(center_x - half_len, center_y + c - bar_w / 2, za, center_x + half_len, center_y + c + bar_w / 2, zb))
    lattice = geo.union(bars, 'vent grid')
    return geo.intersection(lattice, geo.cylinder(center_x, center_y, z0, z1, hole_d + 0.2), 'vent grid')


# ----------------------------------------------------------------------------------------------
# EXECUTION
# ----------------------------------------------------------------------------------------------
def params_from_inputs(namespace):
    params = dict(PARAMS)
    for name, default in PARAMS.items():
        value = namespace.get(name)
        if value is None:
            continue
        try:
            params[name] = value if isinstance(default, tuple) else type(default)(value)
        except Exception:
            params[name] = value
    return params


def run_in_rhino(namespace):
    geo = RhinoGeometry()
    try:
        import scriptcontext as sc
        if sc.doc is not None and hasattr(sc.doc, 'ModelAbsoluteTolerance'):
            geo.tolerance = sc.doc.ModelAbsoluteTolerance
    except Exception:
        pass
    result = build_enclosure(geo, params_from_inputs(namespace))
    report = ['Boitier : %.1f x %.1f x %.1f mm ; prise USB-C a %.1f mm sous la face' % result['outer_size']]
    report += geo.messages if geo.messages else ['booleens OK']
    return result, report


OUTPUT_GROUPS = ['PETG_base', 'TPU_base', 'PETG_lid', 'TPU_lid', 'CLEAR', 'TPU_parts', 'PETG_parts', 'REF']

if __name__ == '__main__' or 'ghenv' in globals():
    try:
        import Rhino  # noqa
        rhino_available = True
    except Exception:
        rhino_available = False
    if rhino_available:
        enclosure, report = run_in_rhino(globals())
        if 'ghenv' in globals():
            PETG_base = flatten(enclosure['PETG_base'])
            TPU_base = flatten(enclosure['TPU_base'])
            PETG_lid = flatten(enclosure['PETG_lid'])
            TPU_lid = flatten(enclosure['TPU_lid'])
            CLEAR = flatten(enclosure['CLEAR'])
            TPU_parts = flatten(enclosure['TPU_parts'])
            PETG_parts = flatten(enclosure['PETG_parts'])
            REF = flatten(enclosure['REF'])
            log = '\n'.join(report)
        else:
            import System.Drawing as SD
            doc = Rhino.RhinoDoc.ActiveDoc
            layer_colors = dict(PETG_base=(70, 110, 160), TPU_base=(230, 120, 40), PETG_lid=(120, 160, 210),
                                TPU_lid=(240, 150, 60), CLEAR=(200, 230, 255), TPU_parts=(250, 180, 90), PETG_parts=(150, 170, 200), REF=(60, 140, 80))
            parent_index = doc.Layers.FindByFullPath('LOGGER', -1)
            if parent_index < 0:
                parent_index = doc.Layers.Add('LOGGER', SD.Color.Black)
            for group in OUTPUT_GROUPS:
                layer_index = doc.Layers.FindByFullPath('LOGGER::' + group, -1)
                if layer_index < 0:
                    layer = Rhino.DocObjects.Layer()
                    layer.Name = group
                    layer.Color = SD.Color.FromArgb(*layer_colors[group])
                    layer.ParentLayerId = doc.Layers[parent_index].Id
                    layer_index = doc.Layers.Add(layer)
                attributes = Rhino.DocObjects.ObjectAttributes()
                attributes.LayerIndex = layer_index
                for brep in flatten(enclosure[group]):
                    doc.Objects.AddBrep(brep, attributes)
            doc.Views.Redraw()
            print('\n'.join(report))
