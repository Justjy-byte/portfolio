#!/usr/bin/env python3
"""Generate the synthetic training/eval datasets for the LoRA project.

All examples are ORIGINAL, written for this project from the listing
structure the user's Amazon agent uses (Title + 5 bullet points +
Description). No real Amazon listings were copied. Each example pairs
product keywords with a listing in the fixed format:

    Title: <one line, <= 200 chars>
    Key Features:
    1. ...
    2. ...
    3. ...
    4. ...
    5. ...
    Description: <one short paragraph>

The 24 products below are split 20 train / 4 eval by product, so the
eval prompts use products the model never saw in training (plus 16
held-out keyword variants of train products, for 20 eval items total).
"""
import json
import random
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_products import PRODUCTS_EXTRA

# A second keyword phrasing per product, used as a second training
# example (same product/output, different input wording). This teaches
# the model the format is tied to the product, not to one exact phrase.
# The eval variants use a THIRD phrasing, never used in training.
REWORD = {
    0: "32 oz vacuum insulated steel bottle leakproof wide mouth cold 24h",
    1: "foldable LED desk light dimmable eye care USB port study office",
    3: "TPE yoga exercise mat 6 mm non slip cushioned strap",
    4: "10000mAh battery pack portable charger fast USB-C slim",
    5: "set of 4 stoneware coffee mugs 12oz modern microwave safe",
    6: "15.6in laptop rucksack water resistant charging port anti-theft",
    7: "compact 75% RGB keyboard hot swappable linear switches wireless",
    8: "5 piece chef knife set stainless ergonomic full tang gift",
    10: "ergonomic silent computer mouse 2.4G DPI rechargeable office",
    11: "16ft retractable dog lead reflective brake small medium dogs",
    12: "soy candles set of 4 lavender vanilla 40 hour burn gift box",
    13: "quick dial adjustable dumbbell 5-52.5lb home gym compact",
    14: "HEPA air cleaner large room carbon filter quiet sleep mode",
    16: "solar path lights 8 pack warm white waterproof auto dusk dawn",
    17: "hanging wash bag waterproof large capacity travel organizer",
    18: "surround sound gaming headphones mic PS5 PC Xbox comfortable",
    19: "electric sit stand desk frame memory presets steel sturdy",
    20: "USB portable smoothie blender 20oz travel cup ice crushing",
    22: "magnetic dashboard phone holder 360 suction universal car",
    23: "sonic electric toothbrush 5 modes timer rechargeable case",
    24: "ionic blow dryer 1800W fast dry 3 heat foldable travel",
    25: "round plush donut cat bed washable anti slip small medium",
    26: "lay flat hardcover lined notebook 192 pages pen holder",
    27: "adult cycling helmet light adjustable vents LED rear light",
    28: "4 person family camping tent waterproof easy setup 2 doors",
    29: "quiet deep tissue massage gun 6 speeds 4 heads portable",
    30: "fuzzy logic rice cooker 5 cup delay timer keep warm nonstick",
    31: "clip on chromatic tuner LCD guitar ukulele violin bass",
    32: "200 piece emergency first aid kit waterproof case home car",
    33: "touch bedside lamp 3 brightness warm USB nightstand",
    34: "3 compartment bento box leakproof microwave safe lunch",
    35: "rustproof 2 tier shower caddy adhesive no drill bathroom",
    36: "adjustable speed jump rope ball bearing tangle free fitness",
    37: "silent modern wall clock 12in battery large numbers",
    38: "durable rubber dog chew toy interactive dental medium",
    39: "ceramic planter pots set of 3 drainage saucer indoor",
    40: "contoured blackout silk sleep mask adjustable travel",
    41: "100 piece household tool kit ratchet screwdriver toolbox",
    42: "large leather tote handbag women zipper shoulder work",
    43: "family strategy board game 2-4 players 45 min ages 8+",
    44: "compact windproof travel umbrella auto open close 10 ribs",
    45: "polarized UV400 sunglasses lightweight unisex driving fishing",
    46: "bamboo desk organizer 5 compartments pen holder office",
    47: "IPX8 waterproof phone pouch 2 pack touchscreen beach",
    48: "folding camp chair lightweight cup holder carrying bag",
    49: "rotary electric shaver waterproof rechargeable trimmer men",
    50: "video baby monitor night vision two way audio temperature",
    51: "crystal wine glasses set of 6 15oz dishwasher safe",
    52: "fitness tracker heart rate sleep waterproof 7 day battery",
    53: "soft fleece throw blanket 50x60 machine washable couch",
    54: "portable tabletop charcoal grill foldable legs camping BBQ",
    55: "vitamin C skincare gift set serum moisturizer anti aging",
    56: "portable 1080p mini projector wifi home theater outdoor",
    57: "smart mapping robot vacuum app control pet hair self charging",
    58: "large thermal insulated lunch bag reusable zipper work school",
    59: "LED digital alarm clock dual alarm snooze USB charging",
    60: "orthopedic memory foam dog bed large washable cover",
    61: "silicone baking starter set muffin pan spatula measuring cups",
    62: "backseat car organizer tablet holder kids travel storage",
    63: "blue light reading glasses 3 pack lightweight men women",
    64: "blue light blocking computer glasses 3 pack lightweight",
}

# Each product: keywords (input), and a listing written in the fixed format.
PRODUCTS = [
    {
        "keywords": "insulated stainless steel water bottle, 32 oz, leakproof, double wall vacuum",
        "title": "Insulated Stainless Steel Water Bottle 32 oz - Double Wall Vacuum Flask, Leakproof Sports Bottle with Wide Mouth, Keeps Drinks Cold 24H / Hot 12H",
        "bullets": [
            "Double-wall vacuum insulation keeps drinks cold for 24 hours or hot for 12 hours",
            "Made from food-grade 18/8 stainless steel with no metallic taste and no sweat on the outside",
            "Leakproof flip-top lid with a wide mouth that fits most ice cubes and cup holders",
            "Powder-coat finish gives a secure, slip-free grip for gym, hiking and daily use",
            "32 oz capacity with a lightweight, BPA-free design that is easy to carry all day",
        ],
        "desc": "Stay hydrated anywhere with this 32 oz insulated water bottle. The double-wall vacuum build holds your preferred temperature for hours, while the leakproof lid and wide mouth make it easy to fill, drink and clean. Built for the gym, the trail and the office, it is the one bottle you will reach for every day.",
    },
    {
        "keywords": "LED desk lamp, adjustable brightness, eye care, USB charging port, foldable",
        "title": "LED Desk Lamp with Adjustable Brightness - Eye-Care Table Lamp, 3 Color Modes, USB Charging Port, Foldable Arm for Home Office and Study",
        "bullets": [
            "Three color temperatures and stepless dimming let you set the light for reading, work or rest",
            "Flicker-free, low-blue-light LED panel reduces eye strain during long study sessions",
            "Built-in USB charging port powers your phone or tablet while you work",
            "Foldable arm and rotating head aim the light exactly where you need it",
            "Touch controls with memory function return to your last brightness setting",
        ],
        "desc": "Light your workspace the way you like it with this foldable LED desk lamp. Three color modes and smooth dimming cover every task from late-night reading to video calls, and the USB port keeps your devices charged. The compact folding design saves desk space when the work is done.",
    },
    {
        "keywords": "wireless Bluetooth earbuds, noise cancelling, 30h battery, waterproof IPX5, charging case",
        "title": "Wireless Bluetooth Earbuds with Noise Cancelling - True Wireless Headphones, 30H Total Playtime, IPX5 Waterproof, Charging Case for Workouts and Calls",
        "bullets": [
            "Active noise cancelling blocks background noise so calls and music stay clear",
            "Up to 30 hours of total playtime with the compact charging case",
            "IPX5 water resistance stands up to sweat and rain during workouts",
            "Bluetooth 5.3 gives a fast, stable connection with low audio delay",
            "Three sizes of soft ear tips keep the earbuds secure and comfortable for hours",
        ],
        "desc": "Cut the cord and cut the noise with these true wireless earbuds. Active noise cancelling, 30 hours of total playtime and a sweat-proof build make them a natural fit for workouts, commutes and long calls, while the pocket-size case keeps them charged and ready.",
    },
    {
        "keywords": "yoga mat, non-slip, 6mm thick, eco-friendly TPE, carrying strap",
        "title": "Non-Slip Yoga Mat 6mm Thick - Eco-Friendly TPE Exercise Mat with Carrying Strap, Cushioned Support for Yoga, Pilates and Home Workouts",
        "bullets": [
            "Textured non-slip surface keeps hands and feet steady in every pose",
            "6mm of cushioning protects knees and joints without losing balance",
            "Made from eco-friendly TPE that is latex-free, odor-free and easy to wipe clean",
            "Includes a carrying strap and measures 183 x 61 cm for full-body workouts",
            "Tear-resistant build holds up to daily yoga, Pilates and stretching",
        ],
        "desc": "Find your balance on a mat made for daily practice. The 6mm cushioned TPE surface grips without slipping, protects your joints and wipes clean in seconds. It rolls up with its strap and goes anywhere your workout does.",
    },
    {
        "keywords": "portable phone charger, 10000mAh power bank, fast charging, USB-C, lightweight",
        "title": "Portable Charger 10000mAh Power Bank - Fast Charging USB-C Battery Pack, Lightweight Travel Charger for iPhone, Samsung and Android Phones",
        "bullets": [
            "10000mAh capacity charges most phones two to three times on one fill",
            "18W fast charging tops up your phone quickly through USB-C",
            "Two outputs let you charge a phone and earbuds at the same time",
            "Slim, lightweight body slips into a pocket or small bag for travel",
            "Smart protection guards against overcharge, overheating and short circuits",
        ],
        "desc": "Never hunt for an outlet again with this slim 10000mAh power bank. Fast USB-C charging, dual outputs and smart safety protection keep your phone going through long days, flights and weekends away, all in a pack that fits your pocket.",
    },
    {
        "keywords": "ceramic coffee mug set, 12 oz, set of 4, dishwasher safe, modern design",
        "title": "Ceramic Coffee Mug Set of 4, 12 oz - Modern Stoneware Mugs for Coffee and Tea, Dishwasher and Microwave Safe, Gift Set for Home and Office",
        "bullets": [
            "Set of four 12 oz mugs in a clean, modern design that suits any kitchen",
            "Durable stoneware ceramic keeps coffee hot and resists chips and stains",
            "Comfortable large handles stay cool and are easy to hold",
            "Dishwasher and microwave safe for everyday use with no fuss",
            "Comes in a gift-ready box, ideal for housewarmings and holidays",
        ],
        "desc": "Slow down your mornings with this set of four modern ceramic mugs. The 12 oz stoneware build holds heat well, feels good in the hand and survives the dishwasher and microwave, so your favorite coffee ritual stays effortless.",
    },
    {
        "keywords": "laptop backpack, 15.6 inch, water resistant, USB charging port, anti-theft pocket",
        "title": "Laptop Backpack 15.6 Inch - Water Resistant Travel Backpack with USB Charging Port, Anti-Theft Pocket and Padded Laptop Compartment",
        "bullets": [
            "Padded compartment fits laptops up to 15.6 inches with room for a tablet",
            "Water-resistant fabric and zippers keep your gear dry in rain",
            "Built-in USB charging port connects to your power bank on the go",
            "Hidden anti-theft pocket keeps your wallet and passport secure",
            "Padded shoulder straps and breathable back panel stay comfortable all day",
        ],
        "desc": "Carry your workday on your back with this 15.6 inch laptop backpack. A padded laptop sleeve, water-resistant shell and hidden anti-theft pocket protect what matters, while the USB port and breathable straps make long commutes feel easy.",
    },
    {
        "keywords": "mechanical keyboard, RGB backlit, hot-swappable switches, wireless, compact 75%",
        "title": "Mechanical Keyboard 75% Compact - Hot-Swappable RGB Gaming Keyboard, Wireless Bluetooth and USB-C, Linear Switches for Gaming and Typing",
        "bullets": [
            "Hot-swappable sockets let you change switches without soldering",
            "Per-key RGB backlight with multiple effects and adjustable brightness",
            "Triple connection modes: Bluetooth, 2.4GHz wireless and wired USB-C",
            "Compact 75% layout saves desk space while keeping function keys",
            "Smooth linear switches with PBT keycaps for a crisp, durable feel",
        ],
        "desc": "Type and play your way with this compact 75% mechanical keyboard. Hot-swappable switches, vivid per-key RGB and three connection modes give you a board that adapts to any setup, from late-night gaming to quiet office work.",
    },
    {
        "keywords": "stainless steel kitchen knife set, 5 piece, sharp, ergonomic handle, gift box",
        "title": "Kitchen Knife Set 5 Piece - Stainless Steel Chef Knife Set with Ergonomic Handles, Sharp Professional Knives in Gift Box for Home Cooks",
        "bullets": [
            "Five essential knives cover slicing, dicing, chopping and peeling",
            "High-carbon stainless steel blades hold a sharp edge and resist rust",
            "Ergonomic handles give a balanced, comfortable grip with less fatigue",
            "Full-tang construction adds strength and control for precise cuts",
            "Arrives in a gift box, ready for weddings, housewarmings and holidays",
        ],
        "desc": "Cook with confidence using this five-piece stainless steel knife set. Sharp, balanced blades and comfortable handles make everyday prep faster and safer, and the gift box makes it an easy present for any home cook.",
    },
    {
        "keywords": "running shoes, lightweight, breathable mesh, cushioned sole, men women",
        "title": "Running Shoes for Men and Women - Lightweight Breathable Mesh Athletic Shoes with Cushioned Sole for Running, Walking and Gym Training",
        "bullets": [
            "Breathable mesh upper keeps feet cool and dry on long runs",
            "Lightweight cushioned sole absorbs impact and returns energy",
            "Flexible outsole with grip for road running, gym floors and trails",
            "Padded collar and tongue lock the foot in place without rubbing",
            "Available in a wide range of sizes and colors for men and women",
        ],
        "desc": "Run lighter and farther in these breathable athletic shoes. A cushioned, flexible sole and airy mesh upper keep every step comfortable, from morning jogs to gym sessions and all-day wear.",
    },
    {
        "keywords": "electric kettle, 1.7L, fast boil, auto shut-off, stainless steel, cordless",
        "title": "Electric Kettle 1.7L Stainless Steel - Fast Boil Cordless Tea Kettle with Auto Shut-Off and Boil-Dry Protection for Home and Office",
        "bullets": [
            "1.7L capacity boils a full pot in minutes for tea, coffee or cooking",
            "1500W fast-boil element with automatic shut-off for safety",
            "Cordless 360-degree swivel base lifts off easily for pouring",
            "Food-grade stainless steel interior with a wide opening for cleaning",
            "Boil-dry protection switches the kettle off if it runs empty",
        ],
        "desc": "Boil water fast and safely with this 1.7L stainless steel electric kettle. The cordless swivel base, auto shut-off and boil-dry protection take the worry out of tea time, while the wide mouth makes filling and cleaning simple.",
    },
    {
        "keywords": "wireless mouse, ergonomic, silent clicks, 2.4GHz, adjustable DPI, rechargeable",
        "title": "Wireless Mouse Ergonomic Silent - 2.4GHz Rechargeable Computer Mouse with Adjustable DPI, Quiet Clicks and Comfortable Grip for Office and Home",
        "bullets": [
            "Ergonomic shape fits the hand naturally and reduces wrist strain",
            "Silent clicks keep late-night work and shared offices quiet",
            "Adjustable DPI up to 2400 for precise control on any surface",
            "Rechargeable battery lasts weeks on a single charge via USB-C",
            "Stable 2.4GHz wireless connection with a plug-and-play receiver",
        ],
        "desc": "Work in comfort with this ergonomic wireless mouse. Quiet clicks, adjustable DPI and a hand-friendly shape make long days at the computer easier, and the rechargeable battery means no more hunting for spare batteries.",
    },
    {
        "keywords": "dog leash, retractable, 16 ft, reflective, tangle-free, small medium dogs",
        "title": "Retractable Dog Leash 16 ft - Reflective Tangle-Free Leash with Ergonomic Handle and One-Hand Brake for Small and Medium Dogs",
        "bullets": [
            "16 ft of freedom lets your dog explore while you stay in control",
            "Reflective stitching keeps you both visible on evening walks",
            "Tangle-free tape retracts smoothly with a one-hand brake and lock",
            "Ergonomic anti-slip handle stays comfortable on long walks",
            "Strong, chew-resistant tape built for small and medium dogs",
        ],
        "desc": "Give your dog room to roam without losing control. This 16 ft retractable leash pairs a smooth, tangle-free tape with a one-hand brake and reflective stitching, so walks stay safe and relaxed after dark.",
    },
    {
        "keywords": "scented candle set, soy wax, lavender vanilla, 4 pack, 40h burn time, gift",
        "title": "Scented Candles Set of 4 - Soy Wax Candles with Lavender and Vanilla, 40H Burn Time Each, Relaxing Gift Set for Home and Bath",
        "bullets": [
            "Four calming scents in natural soy wax for a clean, even burn",
            "Each candle burns for up to 40 hours with a steady, low-smoke flame",
            "Cotton wicks and lead-free construction for a safer burn",
            "Reusable glass jars suit bedrooms, bathrooms and living rooms",
            "Beautiful gift box makes it an easy present for any occasion",
        ],
        "desc": "Fill your home with calm using this set of four soy wax candles. Lavender, vanilla and two more relaxing scents burn cleanly for up to 40 hours each, turning an ordinary evening into a small ritual.",
    },
    {
        "keywords": "adjustable dumbbell set, 5-52.5 lbs, quick dial, space saving, home gym",
        "title": "Adjustable Dumbbell Set 5-52.5 lbs - Quick-Dial Weight Set for Home Gym, Space-Saving Strength Training for Men and Women",
        "bullets": [
            "One dial replaces a full rack, adjusting from 5 to 52.5 lbs in seconds",
            "Quick-change dial lets you switch weights between sets without stopping",
            "Steel core and durable molding stand up to daily home workouts",
            "Space-saving design fits apartments and small home gyms",
            "Textured handles keep a secure grip even during sweaty sessions",
        ],
        "desc": "Build strength without a room full of weights. This quick-dial adjustable dumbbell covers 5 to 52.5 lbs in one compact set, so you can move from warm-up to heavy lifts in seconds and store it all in one corner.",
    },
    {
        "keywords": "air purifier, HEPA filter, large room, quiet sleep mode, activated carbon",
        "title": "Air Purifier with HEPA Filter for Large Rooms - Quiet Air Cleaner with Activated Carbon Filter, Sleep Mode and Air Quality Display",
        "bullets": [
            "True HEPA filter captures 99.97% of dust, pollen and pet dander",
            "Activated carbon layer reduces household odors and smoke",
            "Covers large rooms up to 1000 sq ft with three fan speeds",
            "Quiet sleep mode runs at a whisper for undisturbed nights",
            "Air quality display and filter-change reminder take out the guesswork",
        ],
        "desc": "Breathe easier at home with this HEPA air purifier for large rooms. It traps dust, pollen and pet dander, cuts odors with activated carbon and runs quietly overnight, with a display that shows your air quality at a glance.",
    },
    {
        "keywords": "baby stroller, lightweight, foldable, one-hand fold, storage basket, canopy",
        "title": "Lightweight Baby Stroller - Foldable Stroller with One-Hand Fold, Large Storage Basket and Sun Canopy for Travel and Daily Walks",
        "bullets": [
            "One-hand fold collapses the stroller in seconds for car trunks and travel",
            "Lightweight aluminum frame is easy to lift, push and steer",
            "Large under-seat basket holds diaper bags, shopping and toys",
            "Extendable sun canopy with peek-a-boo window protects from sun and wind",
            "Multi-position recline and five-point harness keep baby safe and comfy",
        ],
        "desc": "Make every outing simpler with this lightweight, foldable stroller. One-hand folding, a roomy basket and a sun canopy cover the daily walk and the weekend trip alike, while the reclining seat keeps your little one comfortable.",
    },
    {
        "keywords": "solar garden lights, outdoor, waterproof, 8 pack, auto on off, warm white",
        "title": "Solar Garden Lights Outdoor Waterproof 8 Pack - Warm White Pathway Lights with Auto On/Off, Solar Powered Landscape Lights for Yard and Walkway",
        "bullets": [
            "Solar powered with no wiring or electricity bills, charges by day and lights by night",
            "Automatic on/off sensor turns the lights on at dusk and off at dawn",
            "IP65 waterproof build stands up to rain, snow and summer heat",
            "Warm white LEDs create a soft glow along paths, gardens and patios",
            "Tool-free installation: push into the ground and they are ready to go",
        ],
        "desc": "Light your garden the easy way with this eight-pack of solar pathway lights. They charge in the sun, switch on by themselves at dusk and glow warm white along your walkway, with no wiring and no running costs.",
    },
    {
        "keywords": "travel toiletry bag, hanging, waterproof, large capacity, organizer, men women",
        "title": "Hanging Travel Toiletry Bag - Waterproof Cosmetic Organizer with Large Capacity, Hanging Hook and Multiple Pockets for Men and Women",
        "bullets": [
            "Hanging hook keeps toiletries at eye level in any bathroom",
            "Waterproof lining protects your bag from spills and leaks",
            "Large main compartment plus mesh pockets organize bottles of every size",
            "Compact fold packs flat in a suitcase and opens into a full organizer",
            "Durable zippers and easy-clean fabric built for frequent travel",
        ],
        "desc": "Pack your toiletries once and stop digging for them. This hanging travel bag opens into a full organizer with a hook, waterproof lining and pockets for every bottle, then folds flat when the trip is over.",
    },
    {
        "keywords": "gaming headset, surround sound, noise cancelling mic, comfortable, PS5 PC Xbox",
        "title": "Gaming Headset with Surround Sound - Noise Cancelling Microphone, Comfortable Over-Ear Headphones for PS5, PC and Xbox Gaming",
        "bullets": [
            "Virtual surround sound puts footsteps and game cues all around you",
            "Noise-cancelling microphone keeps your voice clear for teammates",
            "Soft memory-foam ear cups stay comfortable through long sessions",
            "Works with PS5, PC, Xbox and mobile through a 3.5mm jack or USB",
            "Durable, lightweight frame with an adjustable headband for any fit",
        ],
        "desc": "Hear the game and be heard with this surround-sound gaming headset. A noise-cancelling mic, plush ear cups and cross-platform support make it a solid pick for long nights of ranked play and casual sessions alike.",
    },
    {
        "keywords": "standing desk frame, electric, height adjustable, memory presets, sturdy steel",
        "title": "Electric Standing Desk Frame - Height Adjustable Desk Base with Memory Presets, Sturdy Steel Frame, Fits Desktops 48-72 Inches",
        "bullets": [
            "Electric motor adjusts height smoothly from sitting to standing in seconds",
            "Four memory presets save your favorite sitting and standing heights",
            "Heavy-duty steel frame supports up to 270 lbs with a stable, wobble-free lift",
            "Fits desktop sizes from 48 to 72 inches for home offices and studios",
            "Quiet motor and anti-collision sensor protect your desk and gear",
        ],
        "desc": "Stand up to your workday with this electric standing desk frame. Smooth height adjustment, four memory presets and a rock-solid steel build turn any desktop into a sit-stand workstation that fits how you actually work.",
    },
    {
        "keywords": "blender, personal, 20 oz, portable, USB rechargeable, smoothie maker",
        "title": "Personal Blender Portable 20 oz - USB Rechargeable Smoothie Maker with Travel Cup, Stainless Steel Blades for Shakes and Smoothies",
        "bullets": [
            "20 oz travel cup blends and goes, no extra container to wash",
            "USB rechargeable battery powers up to 15 blends per charge",
            "Six stainless steel blades crush ice, fruit and frozen berries",
            "One-button operation with a safety lock for easy, worry-free use",
            "Leakproof lid and BPA-free cup are easy to rinse clean in seconds",
        ],
        "desc": "Blend anywhere with this portable 20 oz personal blender. USB charging, ice-crushing blades and a travel cup that doubles as the blending jar make smoothies, shakes and iced coffee a one-button job, at the gym or at your desk.",
    },
    {
        "keywords": "toddler building blocks, wooden, 100 pieces, educational, storage box, ages 3+",
        "title": "Wooden Building Blocks for Toddlers 100 Pieces - Educational Stacking Toy Set with Storage Box, Safe Non-Toxic Blocks for Ages 3 and Up",
        "bullets": [
            "100 wooden blocks in varied shapes and bright colors for endless building",
            "Smooth, sanded edges and non-toxic paint keep play safe for little hands",
            "Builds creativity, balance and fine motor skills through open play",
            "Includes a sturdy storage box so clean-up is part of the fun",
            "For ages 3 and up, a classic toy that grows with your child",
        ],
        "desc": "Spark big imaginations with 100 classic wooden blocks. Bright colors, smooth edges and endless shapes invite toddlers to stack, sort and build, while the storage box keeps everything tidy when playtime ends.",
    },
    {
        "keywords": "car phone mount, dashboard, magnetic, 360 rotation, strong suction, universal",
        "title": "Car Phone Mount Magnetic Dashboard Mount - 360 Rotation Phone Holder with Strong Suction Cup, Universal Fit for Smartphones and GPS",
        "bullets": [
            "Strong magnetic hold keeps your phone steady on bumpy roads",
            "360-degree rotation sets the perfect viewing angle in seconds",
            "Powerful suction cup grips the dashboard or windshield without slipping",
            "Universal design fits most smartphones with or without a case",
            "One-hand placement and removal keeps your eyes on the road",
        ],
        "desc": "Keep navigation in view and your hands on the wheel with this magnetic car phone mount. A strong suction base, 360-degree rotation and one-hand use make every drive safer and simpler.",
    },
]


def render(p):
    lines = [f"Title: {p['title']}", "Key Features:"]
    lines += [f"{i+1}. {b}" for i, b in enumerate(p["bullets"])]
    lines.append(f"Description: {p['desc']}")
    return "\n".join(lines)


def make_example(p):
    prompt = (
        "Write an Amazon product listing for the following product.\n"
        f"Product keywords: {p['keywords']}\n"
        "Output format:\n"
        "Title: <one line>\n"
        "Key Features:\n"
        "1. ...\n2. ...\n3. ...\n4. ...\n5. ...\n"
        "Description: <one paragraph>"
    )
    return {"prompt": prompt, "completion": render(p), "keywords": p["keywords"]}


def main():
    rng = random.Random(42)
    all_products = PRODUCTS + PRODUCTS_EXTRA
    assert len(all_products) == 65, len(all_products)
    # Hold out 4 whole products for eval (never seen in training).
    eval_idx = {2, 9, 15, 21}  # earbuds, kettle, garden lights, blocks
    eval_products = [all_products[i] for i in sorted(eval_idx)]
    train_products = [p for j, p in enumerate(all_products) if j not in eval_idx]
    assert len(train_products) == 61
    # 122 train examples: 61 products x 2 keyword phrasings each
    # (original keywords + the REWORD phrasing, keyed by all_products index;
    # eval uses a third phrasing).
    train = []
    for j, p in enumerate(all_products):
        if j in eval_idx:
            continue
        train.append(make_example(p))
        p2 = dict(p)
        p2["keywords"] = REWORD[j]
        train.append(make_example(p2))
    # Eval: 20 prompts = 4 held-out products + 16 keyword-variant prompts
    # built from train products with a THIRD phrasing (never used in train).
    eval_items = [make_example(p) for p in eval_products]
    variants = [
        ("insulated water bottle 32oz steel flask leak proof vacuum double wall", 0),
        ("LED table lamp dimmable eye protection USB charger folding", 1),
        ("non slip exercise yoga mat thick TPE eco strap", 3),
        ("10000 mAh portable battery charger USB-C fast charge light", 4),
        ("ceramic mug set 4 pieces 12oz dishwasher safe modern", 5),
        ("15.6 inch laptop bag water resistant USB port anti theft", 6),
        ("RGB mechanical keyboard 75 percent hot swappable wireless compact", 7),
        ("kitchen knives 5 piece stainless steel ergonomic gift box", 8),
        ("lightweight breathable running shoes cushioned mesh men women", 10),
        ("silent ergonomic wireless mouse rechargeable DPI adjustable", 11),
        ("retractable dog lead 16ft reflective tangle free small medium", 12),
        ("soy wax scented candles lavender vanilla 4 pack long burn gift", 13),
        ("adjustable dumbbells quick dial 5 to 52.5 lbs home gym space saving", 14),
        ("HEPA air purifier large room quiet carbon filter sleep mode", 16),
        ("folding lightweight baby stroller one hand fold basket canopy", 17),
        ("hanging toiletry bag waterproof organizer large capacity travel", 18),
    ]
    for kw, idx in variants:
        p = dict(train_products[idx])
        p["keywords"] = kw
        eval_items.append(make_example(p))
    assert len(train) == 122 and len(eval_items) == 20, (len(train), len(eval_items))
    with open("data/train.jsonl", "w", encoding="utf-8") as f:
        for ex in train:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    with open("data/eval.jsonl", "w", encoding="utf-8") as f:
        for ex in eval_items:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    print(f"train={len(train)} eval={len(eval_items)} products={len(all_products)}")


if __name__ == "__main__":
    main()
