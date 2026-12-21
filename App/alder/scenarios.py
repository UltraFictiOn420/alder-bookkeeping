"""Fictional staff, trading partners and work orders for the regional training books."""

# Location, office prefix, time zone, calling area, industry details, customers, suppliers and staff.
REGIONAL={
"Studio":("Edmonton","JD","America/Edmonton","780",
 "Brand identities|Packaging design|Campaign artwork","Colour proofing press","Proof paper roll",
 ["Harbour House","Fable Coffee","Slate & Pine","Moss Printworks","Willow Properties"],
 "The studio sends packaging proofs to a small printer. Compare the approved estimate with the customer invoice and check the designer's overtime before payday.",
 [("Morgan Roy","Studio director",62400),("Neha George","Art director",73800),("Jamie Chen","Design coordinator",24.5),("Eden Frost","Print assistant",21),("Rory Kwan","Junior designer",25)]),
"Retail":("Eugene","FG","America/Los_Angeles","541",
 "Counter stationery|Corporate gift sets|School supply bundles","Digital paper cutter","Greeting card pack",
 ["Alder Street Books","Osprey Learning Club","River Rock Events","Silver Bay Paper","Market Walk Properties"],
 "School bundles and custom stationery share a cutting station. Track wholesale deposits, a replenishment order and weekend counter shifts.",
 [("Maria Ortiz","Store manager",62800),("Cole Green","Buyer",54300),("Bridget Vo","Stationery specialist",23),("Terry Young","Saturday cashier",18),("Hugo Kim","Stock associate",19)]),
"Consulting":("Ottawa","LA","America/Toronto","613",
 "Process reviews|Team workshops|Monthly retainers","Presentation equipment","Workshop workbook",
 ["Hillgate Credit Circle","Sable Creek Systems","Monarch Gardens","Willow Workshop Press","Lansdowne Office Suites"],
 "A new facilitator has joined the Ottawa office. Compare workshop fees, printed materials and travel costs before billing a retainer.",
 [("Geneva Neri","Managing consultant",94500),("Bilal Habib","Research lead",76200),("Anton Holt","Facilitator",38),("Mira Doyle","Event host",23),("Sana Riaz","Research analyst",30)]),
"Construction":("Spokane","CR","America/Los_Angeles","509",
 "Framing packages|Renovation milestones|Exterior repairs","Compact site excavator","Anchor bolt pack",
 ["South Lane Offices","Summit View Homes","Palouse Stables","Dawn Ridge Lumber","Fir Street Yards"],
 "Crews split their week between renovations and exterior repairs. Track materials against site work and check a progress payment before the next order.",
 [("Casey Walsh","Project manager",89500),("Jeanette Miller","Site estimator",71100),("Leo Santos","Lead carpenter",36),("Nick Ford","Weekend yard clerk",21),("Tia Snow","Framing apprentice",26)]),
"Restaurant":("Sherbrooke","RP","America/Toronto","819",
 "Lunch service|Pastry boxes|Catering weekends","Steam oven","Coffee bean bag",
 ["Atelier des Lilas","Club des Mélèzes","Rivage Réceptions","Moulin des Bouleaux","Les Terrasses du Pin"],
 "Catering deposits arrive before weekend service. Compare the counter totals with your statement and use the fictional Québec register for payroll.",
 [("Amélie Fortin","Chef propriétaire",66200),("Olivier Giroux","Catering manager",58000),("Alice Tremblay","Line cook",24),("Maxime Noël","Weekend server",18),("Jade Nguyen","Barista",20)]),
"E-commerce":("Fort Collins","FS","America/Denver","970",
 "Trail packs|Outdoor accessories|Wholesale field kits","Shipping label station","Insulated flask",
 ["High Pass Outfitters","Trailmarker Guides","North Ridge Camp","Boulder Fork Wholesale","Aspen Road Storage"],
 "The warehouse ships wholesale kits and web orders. Follow packing hours, restock a best seller and match the latest customer transfer.",
 [("Valerie Vega","Operations director",74600),("Chloe Dean","Shop lead",58900),("Drew Hansen","Fulfilment lead",27),("Carmen Park","Weekend packer",19),("Sid Cooper","Shipping clerk",21)]),
"Manufacturing":("Kelowna","TF","America/Vancouver","250",
 "Custom brackets|Assembly runs|Shop fabrication","CNC bending press","Stainless blank",
 ["Pinecone Outfitters","Vineyard Lane Systems","Granite Doorworks","Westbank Sheet Supply","Orchard Industrial Park"],
 "The press crew produces small batches for three repeat customers. Follow raw materials through the shop and compare equipment costs with production revenue.",
 [("Olivia Sun","Production manager",86400),("Adam Vincent","Quality lead",71800),("Noor Ahmad","Press operator",34),("Devon Li","Weekend shipper",24),("Charlotte May","Assembly technician",26)]),
"Rental":("Duluth","NR","America/Chicago","218",
 "Equipment rentals|Event packages|Setup services","Enclosed delivery trailer","Reusable cable set",
 ["Oak Harbour Lodge","Portside Makers","Arrowhead Events","Anchor Lake Rigging","Canal Bay Storage"],
 "Event crews rent out equipment, deliver it and set it up. Trace setup hours and check the loan principal separately from interest.",
 [("Victor James","Branch manager",71800),("Sofia Allen","Booking lead",54900),("Taylor Ellis","Setup technician",28),("Robin King","Weekend host",19),("Nina Clarke","Rental attendant",21)]),
"Professional":("Saskatoon","SS","America/Regina","306",
 "Site surveys|Boundary plans|Construction staking","Survey total station","Field marker pack",
 ["Ridge Road Estates","Southbank Planning","River Prairie Cabins","Parkland Geomatics Supply","Prairie Bench Offices"],
 "Field crews prepare boundary plans and stake new builds. Review travel costs, recoverable inputs and an apprentice's time before signing off on payroll.",
 [("Kira Wilson","Principal surveyor",91200),("Marcus Bell","Drafting lead",72000),("Celia Wu","Field surveyor",37),("Omar Singh","Records clerk",22),("June Price","Survey assistant",26)])
}
AREAS=["780","403","403","403","780","403"]
EXTRA={
 "Heating & plumbing":("Filter cartridge","Brass coupling","Mechanical"),
 "Bakery & cafés":("Pastry carton","Butter case","Bakehouse"),
 "Farm equipment repair":("Bearing kit","Fuel filter","Field shop"),
 "Landscape & snow":("Mower blade","De-icer bag","Grounds"),
 "Freight & logistics":("Cargo strap","Pallet cover","Freight"),
 "Mountain hospitality":("Guest amenity kit","Coffee sachet box","Guesthouse"),
 "Studio":("Ink cartridge","Mounting board","Design"),
 "Retail":("Notebook","Envelope set","Retail"),
 "Consulting":("Workshop badge set","Learning journal","Advisory"),
 "Construction":("Joist hanger","Fastener box","Site"),
 "Restaurant":("Takeout carton","Cocoa tin","Café"),
 "E-commerce":("Dry bag","Packing carton","Shipping"),
 "Manufacturing":("Cutting disc","Fastener kit","Assembly"),
 "Rental":("LED fixture","Safety clamp","Rentals"),
 "Professional":("Survey stake","Marking paint","Field team")
}

def details(scenario,alberta,scenarios):
    name,country,region,currency,framework,_=scenarios[scenario]
    if scenario in alberta:
        seq=list(alberta).index(scenario)
        _,city,work,equipment,stock,volumes,parties,brief,team=alberta[scenario]
        prefix=["CF","OE","CB","JB","BS","PR"][seq]
        zone="America/Edmonton"
        area=AREAS[seq]
        price=[1130,930,1280,1040,1260,1100][seq]
        cost=[12000,15600,27600,28800,13200,14400][seq]
        rent=[3400,3800,3200,2800,4350,6200][seq]
    else:
        seq=6+list(REGIONAL).index(scenario)
        city,prefix,zone,area,work,equipment,stock,parties,brief,roles=REGIONAL[scenario]
        jobs=work.split("|")
        story=[f"Approves {jobs[0].lower()} and reviews the weekly hours with the team.",
               f"Coordinates {jobs[1].lower()} for {parties[1]}. Checks supplier invoices before payment.",
               f"Handles {jobs[2].lower()}. A skills review changed the hourly rate during the season.",
               f"Covers Saturdays at the {city} location and checks stock on hand.",
               f"Joined the {city} team two months ago. Trains with {roles[2][0]}."]
        team=[(*r,story[i]) for i,r in enumerate(roles)]
        price,cost,rent=[
          (875,9600,1950),(710,7200,2850),(1260,7200,2400),(1640,38400,3350),
          (825,14400,3250),(935,7200,2750),(1450,36000,3980),(905,14400,2950),
          (1310,19200,2420)][seq-6]
        profile=[8,8,9,9,10,11,10,9,10,10,11,12] if scenario not in ("Construction","Rental","Professional") else [6,7,8,9,11,13,14,13,11,9,8,6]
        volumes=[v+(seq+i)%2 for i,v in enumerate(profile)]
    return dict(name=name,country=country,region=region,currency=currency,framework=framework,city=city,
        prefix=prefix,zone=zone,area=area,work=work,equipment=equipment,stock=stock,parties=parties,brief=brief,
        team=team,seq=seq,price=price,cost=cost,rent=rent,volumes=volumes,extra=EXTRA[scenario],sector=scenario)

