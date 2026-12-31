# What the toy repair shop, its room and the two who work there have in common: the sign's symbol and the red glass door.
# Run by town_houses.py (repair), city_rooms.py (repair) and menders.py. Needs only cos, sin, pi and, for the door, world.py's helpers.
def repair_symbol():                                       # drawn in a circle of radius 1: a hand saw and a mallet in solid ink, crossed, and a big red cross over them. What makes each tool plain to see sits in the corners the cross leaves open. [(paint, outline (x, z), layer)]
    turned_ = lambda ps, a: [[(x*cos(a)-z*sin(a), x*sin(a)+z*cos(a)) for x, z in p] for p in ps]
    edge = lambda x: -.075-.075*(.95-x)/1.45                                                    # the saw's cutting edge: the blade gets wider towards the grip
    saw = [[(-.50, edge(-.50)), (.95, edge(.95)), (.95, .02), (.82, .17), (-.50, .17)]]+[[(x, edge(x)+.01), (x+.0575, edge(x)-.095), (x+.115, edge(x)+.01)] for x in (.835-.115*k for k in range(11))]      # blade and teeth
    ro = [(-.40, -.17), (-.40, .20), (-.56, .26), (-.72, .37), (-.84, .37), (-.88, .30), (-.90, .10), (-.90, -.12), (-.88, -.30), (-.84, -.37), (-.72, -.36), (-.56, -.24)]
    ri = [(-.60, -.10), (-.60, .10), (-.63, .16), (-.68, .19), (-.73, .19), (-.76, .16), (-.77, .06), (-.77, -.06), (-.76, -.16), (-.73, -.19), (-.68, -.19), (-.63, -.16)]
    saw += [[ro[k], ro[(k+1)%12], ri[(k+1)%12], ri[k]] for k in range(12)]                                                   # the grip, with a slot for the hand
    mallet = [[(-.93, -.07), (-.89, -.11), (.60, -.085), (.60, .085), (-.89, .11), (-.93, .07)], [(.52, -.31), (.56, -.35), (.84, -.35), (.88, -.31), (.88, .31), (.84, .35), (.56, .35), (.52, .31)], [(.87, -.08), (.95, -.08), (.95, .08), (.87, .08)]]
    cross = lambda l, w: [(-w, -l), (w, -l), (w, -w), (l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w)]
    return [('ink', p, 0) for p in turned_(saw, pi/4)+turned_(mallet, 3*pi/4)]+[('white', cross(.600, .225), 1), ('red', cross(.560, .185), 2)]
def symbol_on(r, y, paints, t=.004):                       # the same as thin pieces on a board at this y, facing -Y; paints = {'ink', 'white', 'red'}
    return [prism([(q*r, z*r) for q, z in p], y-t*(l+1), y, paints[k], 0) for k, p, l in repair_symbol()]
def glass_leaf(w, h, z, y, m, glass):                      # a square-topped door that is nearly all window: a slim frame, two by three panes with the glass deep in it, a low panel and a long brass handle
    s, t, lo = .030, .032, .115; x0 = w/2-s; g0, g1 = z+lo, z+h-t; H_ = g1-g0; Y0, Y1 = y-.058, y-.034; ym = (Y0+Y1)/2; dy = Y1-Y0
    d = [box((e*(w/2-s/2-.001), ym, z+h/2), (s, dy, h-.004), m, .004, 'Z') for e in (1, -1)]+[box((0, ym, z+h-t/2-.002), (w-.004, dy, t), m, .004, 'X'), box((0, ym, z+lo/2+.001), (w-.004, dy, lo), m, .004, 'X'), box((0, Y0-.002, z+lo/2), (w-.085, .008, lo-.045), RED2, .003, 'X')]
    d += [box((0, y-.040, (g0+g1)/2), (2*x0+.004, .004, H_+.004), glass, 0), box((0, y-.045, (g0+g1)/2), (.011, .015, H_), m, .001, 'Z')]+[box((0, y-.045, g0+H_*k/3), (2*x0, .014, .011), m, .001, 'X') for k in (1, 2)]
    d += [box((-w/2+.012, Y0-.003, z+h*q), (.024, .008, .050), GOLD, .002) for q in (.13, .5, .87)]                                # hinges
    xh = w/2-s/2; return d+[rod((xh, Y0-.020, z+h*.47), .0060, .115, GOLD, 'Z', .002, 14)]+[rod((xh, Y0-.010, z+h*.47+e*.045), .0050, .022, GOLD, 'Y', .001, 10) for e in (1, -1)]
