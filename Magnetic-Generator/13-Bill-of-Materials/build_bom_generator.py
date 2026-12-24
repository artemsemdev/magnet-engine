"""Parts list of the magnet generator with its water drive: 07-CAD/parts_manifest.json -> bom-generator.md, bom-generator.csv

Quantities come from the CAD manifest; the script stops if a part is missing. Prices and links are in the table SHOP.
Lines without a price that was seen in a shop are marked ESTIMATE.
Run from the project root: .venv/bin/python -B 13-Bill-of-Materials/build_bom_generator.py      After it run build_bom_anker.py, which adds this list to the whole system.
"""
import csv, json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
man = json.load(open(P('07-CAD', 'parts_manifest.json')))
WND = json.load(open(P('03-Engineering', 'design_params.json')))
WND = WND['derived']['windings'][WND['stator']['main_winding']]
need = {p['id']: len(p['instances']) for p in man['parts']}
rows, used = [], set()

# Prices seen in shops: name, maker, article, specs, dimensions, EUR per shop unit incl. VAT, how the price was seen, date, link
KEYS = ('name', 'manufacturer', 'article_number', 'specs', 'dimensions', 'unit_price_eur', 'price_evidence', 'checked_date', 'url')
SHOP = [dict(zip(KEYS, r)) for r in [
    ('Disc magnet NdFeB D25x7', 'Maqna', 'SB-25x7-N42-N', 'grade N42; coating Ni-Cu-Ni; axial through thickness; holding force 10.31 kg; max 80 C', 'D25x7 mm +/-0.1', 1.65, 'page', '2026-12-23', 'https://www.maqna.de/neodym-scheibenmagnet-25x7mm-vernickelt-grade-n42'),
    ('Steel disc 200x4 mm with 20 mm center hole', 'Metallbau-Systems (MBS)', 'UNVERIFIED', 'S235; plasma cut; diameter +/-0.5 mm; cut face angle about 8 deg', 'D200 x 4 mm, hole 20 mm', 9.45, 'page', '2026-12-23', 'https://www.mbs-systems.de/Stahlronde-mit-Innenloch-S235-Staerke-4mm-bis-O250mm-AD200mm-ID20mm'),
    ('Enameled copper wire 0.50 mm grade 2, per kg', 'Dahren Sweden (elosal.de)', 'DR-0500K', 'grade 2; class H; temperature index >=200 C; about 555 m/kg; 0.08706 ohm/m', 'D0.50 mm', 51.17, 'page', '2026-12-23', 'https://elosal.de/Kupferlackdraht-05mm-G2'),
    ('BEST: sprocket 06B-1 Z20 for taper bush 1008, used as flange hub', 'STW', 'STW-022709', 'C45 steel, not hardened, can be drilled and tapped; solid disc with hub on one side; needs bush 1008-12', 'flange (tooth) OD 64.6; flange thickness 5.3; boss OD 46; total length 22 (bush 22.3); tooth root D 54.5 [CALC]; NO bolt holes supplied: drill 4x M4 on PCD 44 (own design value)', 6.02, 'page', '2026-12-23', 'https://www.antriebstechnik.shop/Kettenrad-06B-1-Z-20-fuer-Taperbuchse-1008/STW-022709'),
    ('BEST, part 2: taper bush 1008-12, clamps the shaft', 'STW', 'STW-024776', 'cast iron; 2 grub screws 1/4 in BSW, 5.6 Nm; keyway 4x1.8 (key not needed here)', 'bore 12; OD 35; length 22.3; taper 8 deg', 4.70, 'page', '2026-12-23', 'https://www.antriebstechnik.shop/1008-12/STW-024776'),
    ('Precision shaft 12 mm h6, hardened and ground, per meter', 'Motedis', '12h6', 'CF53; HRC 60 +/-2; h6', 'D12 mm; stock lengths 500, 1000, 1980 mm', 8.42, 'page', '2026-12-23', 'https://www.motedis.com/en/Precision-shaft-12-mm-h6-steel-hardened-and-ground'),
    ('Spacer sleeve M5 x 25 mm, round, no thread, brass nickel plated', 'Ettinger via Buerklin', '005.55.253 (Buerklin 17H1299)', 'brass, nickel plated', 'ID 5.4 x OD 10 x L 25 mm', 1.02, 'search_snippet', '2026-12-23', 'https://www.buerklin.com/en/p/ettinger/spacer-bolts/005-55-253/17H1299'),
    ('Epoxy resin L + hardener GL 2, 930 g kit', 'R&G', '1041001-AP', 'pot life 210 min; HDT 73 C after post-cure; Tg >85 C after 15 h at 70 C; mix 100:30 by weight', 'kit', 25.35, 'page', '2026-12-23', 'https://www.r-g.de/en/art/104100AP/'),
    ('E-glass fabric 80 g/m2, plain weave, 1 m pack', 'R&G (Interglas)', '1901101', 'FK 144 finish; about 0.088 mm per ply', '1.03 m2', 5.72, 'page', '2026-12-23', 'https://www.r-g.de/en/art/190110'),
    ('Polyimide (Kapton-type) tape 25 mm x 33 m', '3DJAKE', 'UNVERIFIED', 'polyimide', '25 mm x 33 m', 6.49, 'page', '2026-12-23', 'https://www.3djake.de/3djake/kapton-klebeband'),
    ('Deep-groove ball bearing 6201-2Z', 'SKF', '6201-2Z', 'metal shields; lower friction, not watertight', '12x32x10 mm', 3.42, 'page', '2026-12-23', 'https://www.agrolager.de/product_info.php?products_id=11060208'),
    ('Wave washer EPL24 for bearing 6201', 'eBay seller', 'EPL24', 'bearing preload washer', 'for 32 mm housing bore; own dimensions and spring force not found', 6.82, 'search_snippet', '2026-12-23', 'https://www.ebay.de/itm/123236965554'),
    ('Set collar DIN 705 A 12, zinc plated, 10 pcs', 'schraubenhimmel.de', '42518', 'galvanized steel, set screw DIN 553', 'ID 12 x OD 22 x width 12 mm', 8.58, 'page', '2026-12-23', 'https://www.schraubenhimmel.de/scheiben/stellringe-mit-gewindestiften-din-705/42518/din-705-verzinkt-form-a-12x22x12-stellringe-leichte-reihe-mit-gewindestift-din-553'),
    ('Threaded rod M5x1000 DIN 976 A2', 'normreich', '0976A2-A050', 'A2 stainless', 'M5x1000 mm', 1.51, 'page', '2026-12-23', 'https://www.normreich.de/1x-Gewindestange-M5x1000-DIN-976-Form-A-A2'),
    ('Lock nut M5 DIN 985 A2, 100 pcs', 'schraubenhandel24.de', 'UNVERIFIED', 'A2 stainless, nylon insert', 'M5', 1.50, 'search_snippet', '2026-12-23', 'https://www.schraubenhandel24.de/muttern/sicherungsmuttern/din-985/din-985-sicherungsmuttern-edelstahl-a2/din-985-sicherungsmuttern-edelstahl-a2-m5-100st'),
    ('Washer M5 DIN 125 A, A2, used as 1 mm shim', 'normreich', '0125A2-A050', 'A2 stainless', 'ID 5.3 x OD 10 x 1.0 mm', 0.01, 'page', '2026-12-23', 'https://www.normreich.de/1x-Unterlegscheibe-M5-O53-DIN-125-Form-A-A2'),
    ('Heat-set insert M3x5.7, 100 pcs', 'ruthex', 'UNVERIFIED', 'brass', 'M3x5.7 mm', 8.99, 'page', '2026-12-23', 'https://www.3djake.de/ruthex/gewindeeinsatz-m3-100-stueck'),
    ('Heat-set insert M4x8.1, 50 pcs', 'ruthex', 'UNVERIFIED', 'brass', 'M4x8.1 mm', 9.49, 'page', '2026-12-24', 'https://www.3djake.de/ruthex/gewindeeinsatz-m4-50-stueck'),
    ('Socket head screw M5x16 DIN 912 A2, 10 pcs', 'schraubenking.at', 'UNVERIFIED', 'A2 stainless', 'M5x16 mm', 0.92, 'search_snippet', '2026-12-23', 'https://www.schraubenking.at/Zylinderschrauben'),
    ('PC transparent, 1 kg', 'Polymaker PolyLite', 'UNVERIFIED', 'check 1.75 mm variant', 'spool', 34.99, 'page', '2026-12-23', 'https://www.3djake.de/polymaker/polylite-pc-transparent'),
    ('ASA black, 1 kg', '3DJAKE', 'UNVERIFIED', 'check 1.75 mm variant', 'spool', 24.99, 'page', '2026-12-23', 'https://www.3djake.de/3djake/asa-schwarz'),
    ('PETG black, 1 kg', '3DJAKE easyPETG', 'UNVERIFIED', '1.75 mm', 'spool', 24.99, 'page', '2026-12-23', 'https://www.3djake.de/3djake/easypetg-schwarz'),
    ('Compression tee 63 mm x 1 1/2 in female x 63 mm, PN16', 'Unidelta', 'ZZ-JS77140-6315', 'PP; for PE pipe 63 mm; branch 1 1/2 in female thread', '63 x 1 1/2 x 63', 22.00, 'search_snippet', '2026-12-24', 'https://dvs-beregnung.de/t-stueck-90grad-unidelta-mit-verstaerkungsring-aus-edelstahl-mit-gewindeabgang-ig-63-mm-x-1-1-2-zoll-x-63-mm-pn-16-klemm-fitting'),
    ('Ball valve 1 in female / male, full bore, PN25', 'quarzflex', '11038', 'brass; full bore', '1 in', 10.95, 'page', '2026-12-24', 'https://www.quarzflex.de/Kugelhahn-IG-AG-1'),
    ('PE pipe 63 mm, 2 in, 25 m coil', 'Stabilo Sanitaer (eBay)', 'UNVERIFIED', 'PE80; wall thickness and pressure class not seen', 'OD 63 mm x 25 m', 199.50, 'search_snippet', '2026-12-24', 'https://www.ebay.de/itm/276775605632')]]

def shop(article=None, name=None):
    hit = [c for c in SHOP if (article is None or c['article_number'] == article) and (name is None or c['name'].startswith(name))]
    assert len(hit) == 1, (article, name, len(hit))
    return hit[0]

def add(group, name, parts, buy, c=None, alt='', price=None, maker='', article='', specs='', dims='', url='', note=''):
    """parts: CAD ids covered (quantity checked against the manifest); buy: number of shop units."""
    q = 0
    for i in ([parts] if isinstance(parts, str) else parts):
        assert need.get(i), i
        used.add(i); q += need[i]
    if c:
        ev = {'page': 'shop page', 'search_snippet': 'search result, recheck'}.get(c['price_evidence'], c['price_evidence'])
        price = c['unit_price_eur']; maker = maker or c['manufacturer']; article = article or c['article_number']
        specs = specs or c['specs']; dims = dims or c['dimensions']; url = url or c['url']; date = c['checked_date']
    else:
        ev, date = 'ESTIMATE', ''
    rows.append(dict(group=group, name=name, manufacturer=maker, article=article, specs=specs, dimensions=dims,
                     qty_in_machine=q or '', shop_units=buy, unit_price_eur=f'{price:.2f}', total_eur=f'{price*buy:.2f}',
                     price_basis=ev, checked=date, link=url, alternative=alt, note=note))

M, F, H = '1 Magnets, rotor and stator', '2 Bearings, housing and fasteners', '3 Water drive'
add(M, 'Disc magnet NdFeB 25 x 7 mm, N42', 'magnet', 34, shop('SB-25x7-N42-N'), 'supermagnete S-25-07-N, 2.84 EUR at 20+', note='32 in the machine, 2 spare')
add(M, 'Steel disc 200 x 4 mm, hole 20 mm', 'disc_steel', 2, shop(name='Steel disc 200x4'), 'Laser cut from 07-CAD disc.dxf, minimum order 35.70 EUR: no drilling', note='drill with the printed jig')
add(M, 'Enameled copper wire 0.50 mm, grade 2', 'coil', 1, shop('DR-0500K'), 'By the meter, 0.12 EUR/m', note=f"winding {WND['turns']} x {WND['strands']}: {WND['wire_total_with_leads_m']:.0f} m with leads, {WND['mass_copper_kg']:.2f} kg of copper in the coils [CALC]; about 555 m on 1 kg, enough for a few trial coils")
add(M, 'NTC sensor 100 kohm, B 3950 K, bead up to 2.5 mm, with leads', [], 2, price=1.5, specs='100 kohm at 25 C, up to 100 C or more', dims='bead up to 2.5 mm', note='embedded in the stator before potting, coils B2 and C2; the controller closes the water when a coil gets too hot')
add(M, 'Shim rings 5 x 10 mm: 0.1, 0.2 and 0.5 mm, 10 of each', [], 1, price=7.0, specs='DIN 988, steel', dims='5 x 10 mm', note='set the voltage and the air gap on the six spacer sleeves')
add(M, 'Sprocket 06B-1 Z20 used as flange hub', 'hub_sprocket', 2, shop('STW-022709'), 'Turned hub from a local shop')
add(M, 'Taper bush 1008-12', 'taper_bush', 2, shop('STW-024776'), 'Any 1008 bush with 12 mm bore')
add(M, 'Precision shaft 12 h6, 500 mm', 'shaft', 1, shop('12h6'), 'drima24 12100120000, cut to length', note='price is per meter; cut to 148 mm with an abrasive disc')
add(M, 'Centering ring 12 / 20 x 4 mm', 'centering_ring', 2, price=6.0, specs='turned brass or aluminum', dims='12 x 20 x 4 mm', alt='Turn from a bushing', note='no ready-made article found')
add(M, 'Spacer sleeve M5 x 25 mm, brass', 'sleeve', 6, shop('005.55.253 (Buerklin 17H1299)'), 'Motedis N0370, steel')
add(M, 'Hex bolt M5 x 45 DIN 933', 'bolt_m5_hex', 10, price=0.20, specs='class 8.8, zinc plated', dims='M5 x 45', note='any fastener shop')
add(M, 'Dowel pins 4 x 8 and 4 x 40', ['dowel_4x8', 'dowel_4x40'], 1, price=5.0, specs='ISO 2338 / DIN 6325, steel', dims='set, 2 of each')
add(M, 'Epoxy resin L + hardener GL 2, 930 g', [], 1, shop('1041001-AP'), 'R&G 280 g kit, lower heat limit', note='magnets, coils, bearing sleeves')
add(M, 'Glass fabric 80 g/m2', [], 1, shop('1901101'), note='cover layer over the coils')
add(M, 'Polyimide tape 25 mm x 33 m', [], 1, shop(name='Polyimide'))

add(F, 'Ball bearing 6201-2Z (top) and 6201-2RSH (wet side)', 'bearing', 2, shop('6201-2Z'), 'ISB 6201-2RS, 1.92 EUR', note='order one of each; the 2RSH costs 3.40 EUR')
add(F, 'Aluminum tube 35 x 1.5 mm, bearing seat', 'bearing_sleeve', 1, price=6.0, specs='EN AW-6060', dims='35 x 1.5 x 100 mm, cut 2 x 9.5 mm', note='bore to 32 mm if needed; fit not verified')
add(F, 'Wave washer for the 32 mm bore', 'wave_washer', 1, shop('EPL24'), note='spring force not published, about 30 N wanted')
add(F, 'Set collar DIN 705 A 12, 10 pcs', 'collar', 1, shop('42518'), 'STW-019949 clamp collar, 3.18 EUR')
add(F, 'Shim rings DIN 988 12 x 18: 1.0, 0.5, 0.2 and 0.1 mm', 'ring_shim', 1, price=6.0, specs='steel', dims='12 x 18 mm, 10 of 1.0, 5 of each other', note='two 1.0 mm rings in the machine, the others set the air gap')
add(F, 'Threaded rod M5 x 1000, A2', 'tie_rod', 1, shop('0976A2-A050'), note='cut 6 x 101.5 mm')
add(F, 'Lock nut M5 DIN 985 A2, 100 pcs', 'locknut_m5', 1, shop(name='Lock nut M5'))
add(F, 'Washer M5 DIN 125 A2', 'washer_m5', 70, shop('0125A2-A050'), note='sort by thickness for the air gap')
add(F, 'Polycarbonate sheet 3 mm, clear, 300 x 300 mm', ['window_panel', 'inspection_window'], 1, price=12.0, specs='UV stable', dims='3 mm; 12 panes 66 x 18.8, 1 pane 74 x 52', alt='plattenzuschnitt24, 84.43 EUR/m2 (search result)', note='drop test at 11 J before running above 300 rpm')
add(F, 'Heat-set inserts M3 x 5.7, 100 pcs', 'insert_m3', 1, shop(name='Heat-set insert M3'))
add(F, 'Heat-set inserts M4 x 8.1, 50 pcs', 'insert_m4', 1, shop(name='Heat-set insert M4'))
add(F, 'Heat-set inserts M5 x 9.5', 'insert_m5', 1, price=6.0, specs='brass', dims='M5 x 9.5')
add(F, 'M3 screws and nuts, A2, set', ['screw_m3_csk', 'nut_m3', 'screw_m3x16', 'screw_m3x8'], 1, price=9.0, specs=f"M3x14 ISO 10642: {need['screw_m3_csk']}; M3x16: {need['screw_m3x16']}; M3x8: {need['screw_m3x8']}; nuts: {need['nut_m3']}", dims='M3')
add(F, 'M4 screws, nuts and washers, A2, set', ['screw_m4_button', 'washer_m4', 'screw_m4x25', 'locknut_m4', 'screw_m4x20', 'screw_m4x16'], 1, price=14.0, specs=f"M4x8 button: {need['screw_m4_button']}; M4x16: {need['screw_m4x16']}; M4x20: {need['screw_m4x20']}; M4x25: {need['screw_m4x25']}; lock nuts: {need['locknut_m4']}; washers: {need['washer_m4']}", dims='M4')
add(F, 'M5 x 16 screws DIN 912 A2, 10 pcs', 'screw_m5x16', 1, shop(name='Socket head screw M5x16'))

tools = dict(drill_jig=1, magnet_template=1, magnet_pusher=1, coil_former_core=1, coil_former_cheek=1, gap_gauge=1, nozzle_insert_9p2=2)      # tools, and a pair of nozzles for less water
def grams(mat):
    m = sum(p['print']['mass_g_est'] * (need[p['id']] + tools.get(p['id'], 0)) for p in man['parts'] if p.get('material') == mat and p.get('print'))
    return m
asa, petg = grams('ASA'), grams('PETG')
for p in man['parts']:
    if p['category'] == 'printed' and need[p['id']]: used.add(p['id'])
add(F, 'Polycarbonate filament, 1 kg, for the two magnet cages', [], 1, shop(name='PC transparent, 1 kg'), 'print the cages in ASA: up to 11 m of static drop and 35 C air only', note='cage_lower and cage_upper, about 230 g; stands free running at any time (05-Simulations/free_running.json)')
add(F, 'ASA filament, 1 kg', [], math.ceil(asa * 1.15 / 1000), shop(name='ASA black, 1 kg'), 'Polymaker ASA', note=f'{asa:.0f} g in the parts plus 15 % waste [CALC from CAD]')
add(F, 'PETG filament, 1 kg', [], math.ceil(petg * 1.15 / 1000), shop(name='PETG black, 1 kg'), 'Extrudr PETG', note=f'{petg:.0f} g in parts and tools plus 15 % waste [CALC from CAD]')

add(H, 'Tee 63 mm x 1 1/2 in female x 63 mm', [], 1, shop(name='Compression tee 63 mm'), 'for 50 mm pipe: Poliext 50 x 1 1/2 x 50, 11.25 EUR', note='first branch; the second branch is the pipe end')
add(H, 'Pipe end adapter 63 mm x 1 1/2 in female', [], 1, price=10.0, specs='PP compression fitting, PN16', dims='63 x 1 1/2 in')
add(H, 'Reducer 1 1/2 in male to 1 in female', [], 2, price=4.0, specs='brass or PP', dims='1 1/2 x 1 in')
add(H, 'Ball valve 1 in, full bore', [], 2, shop(name='Ball valve 1 in female'), 'any full-bore 1 in valve', note='one per nozzle; 1/2 in parts cost most of the head (04-Calculations/water_inlet.py)')
add(H, 'Hose tail 1 in female x 25 mm', [], 2, price=3.5, specs='brass or PP', dims='bore at least 20 mm')
add(H, 'Hose tail G3/4 male x 25 mm', [], 2, price=3.5, specs='brass or PP; screws into the printed nozzle body', dims='bore at least 19 mm')
add(H, 'Reinforced hose 25 mm inside, by the meter', [], 2, price=5.0, specs='PVC with fabric, at least 6 bar', dims='25 mm, 2 pieces of 0.6 m')
add(H, 'Hose clamps 25-40 mm, stainless', [], 4, price=1.0, dims='25-40 mm')
add(H, 'O-ring 12 x 2 NBR', 'oring_12x2', 2, price=0.30, specs='NBR 70', dims='12 x 2 mm')
add(H, 'PE pipe 63 mm, 25 m', [], 1, shop(name='PE pipe 63'), '50 x 4.6 mm, 176.51 EUR (search result): 83 W instead of 102 W at 11 m of drop (05-Simulations/free_running.json)', note='length depends on the site; a longer pipe loses more')
add(H, 'Intake screen with 63 mm connection', [], 1, price=45.0, note='depends on the site')

add(F, 'Cable 4 x 2.5 mm2 from the generator to the connection box, sensor cable 4 x 0.25 mm2, glands M20 and M12, solder sleeves', [], 1, price=18.0, specs='flexible, for outdoor use', dims='3 m each', note='three phases, fourth core not used; two NTC sensors')

K_ = '4 Tools and consumables'
add(K_, 'Jack screws M6 x 80, full thread, DIN 933', [], 3, price=0.60, specs='class 8.8', dims='M6 x 80', note='lower the upper rotor')
add(K_, 'Index pin 4 x 70 mm, aluminum or brass', [], 1, price=2.0, specs='not magnetic', dims='4 mm rod, 70 mm', note='CAD part index_pin')
add(K_, 'Reamer 4 H7 and drill 3.8 mm', [], 1, price=14.0, specs='HSS', dims='4 H7', note='dowel holes')
add(K_, 'Drills 3.0, 3.3, 3.4, 4.0, 4.5, 5.0, 5.5, 8 mm; taps M4 and M6', [], 1, price=30.0, specs='HSS, for steel', note='only what you do not own')
add(K_, 'Thread locker, medium strength, 10 ml', [], 1, price=8.0, note='16 cage nuts, hub screws')
add(K_, 'Silicone, PTFE tape', [], 1, price=8.0, note='casing flange, water threads')
add(K_, 'M6 x 60 bolt with nut and washers; screw M4 x 12, steel', [], 1, price=1.5, note='coil former; magnet pusher')
add(K_, 'Aluminum straightedge 250 mm, plastic feeler gauge, two aluminum rods 300 mm', [], 1, price=20.0, specs='not magnetic', note='lower air gap; balancing')
add(K_, 'Plywood and wood for stand, cradle and wedges', [], 1, price=12.0, note='stand at least 80 mm high')

missing = [i for i, n in need.items() if n and i not in used]
assert not missing, missing

shipping = 95.0
rows.sort(key=lambda r: r['group'])                                       # stable: keeps the order inside a group
sub = {}
for r in rows: sub[r['group']] = sub.get(r['group'], 0) + float(r['total_eur'])
goods = sum(sub.values()); est = sum(float(r['total_eur']) for r in rows if r['price_basis'] == 'ESTIMATE')
snip = sum(float(r['total_eur']) for r in rows if 'search' in r['price_basis'])
with open(P('13-Bill-of-Materials', 'bom-generator.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
esc = lambda s: str(s).replace('|', '/')
o = ['# Parts list: magnet generator with water drive', '',
     'Made by `build_bom_generator.py` from the CAD model. Prices in EUR including VAT, seen on 2026-12-23 and 2026-12-24. Nothing was ordered.', '',
     'This is stage 2 of the system: the generator that charges the Anker battery. The connection box, the motorized water valves and the cable to the house are in `bom-anker.md`, which also has the total. **Order nothing before the tests J1 to J4 and J12 are passed and the drop of your stream is measured.**', '',
     '| Group | EUR |', '|---|---:|'] + [f'| {g} | {v:.2f} |' for g, v in sub.items()] + [
     f'| Goods | {goods:.2f} |', f'| Shipping, about 12 shops (ESTIMATE) | {shipping:.2f} |', f'| **Total** | **{goods+shipping:.2f}** |', '',
     f'Of the goods, {est:.2f} EUR are ESTIMATES and {snip:.2f} EUR come from search results that must be rechecked. Every part of the CAD model is covered; the script stops if one is missing.', '']
for g in sub:
    o += [f'## {g}', '', '| Part | Maker, article | Needed | Buy | Unit | Total | Price basis | Alternative / note |', '|---|---|---:|---:|---:|---:|---|---|']
    for r in rows:
        if r['group'] != g: continue
        nm = f"[{esc(r['name'])}]({r['link']})" if r['link'].startswith('http') else esc(r['name'])
        ma = ', '.join(x for x in (r['manufacturer'], r['article']) if x and x != 'UNVERIFIED') or '-'
        o.append(f"| {nm} | {esc(ma)} | {r['qty_in_machine']} | {r['shop_units']} | {r['unit_price_eur']} | {r['total_eur']} | {r['price_basis']} | {esc('; '.join(x for x in (r['alternative'], r['note']) if x))} |")
    o.append('')
o += ['Specifications and dimensions of every line are in `bom-generator.csv`.', '']
open(P('13-Bill-of-Materials', 'bom-generator.md'), 'w').write('\n'.join(o))
print({k: round(v, 2) for k, v in sub.items()}, 'goods', round(goods, 2), 'estimate', round(est, 2), 'snippet', round(snip, 2), 'ASA', asa, 'PETG', petg, 'lines', len(rows))
