"""Search-facing notes generated once for each reference document.

The keywords and questions give the small embedding model the words a driver
or customer is likely to use. They are a finding aid only: the operator always
reads the document itself, so nothing here is treated as policy.
"""

ENRICHMENT: dict[int, dict[str, list[str] | str]] = {
    1: {
        "summary": "Sets out what counts as a proper delivery attempt, how a driver cards a parcel, what must be written on the calling card and photographed, the default next-day reattempt on the same route, depot contact after a second failure, charges for third attempts and the seven-day return-to-sender rule.",
        "keywords": ["carded", "calling card", "failed delivery", "no answer", "reattempt", "doorstep abandonment", "attempted scan", "return to sender", "route code", "notes field"],
        "questions": ["What counts as a proper delivery attempt?", "What should I fill in on a calling card?", "When is a reattempt booked and on which route?", "What happens after a second failed attempt?", "How long before a parcel goes back to the sender?"],
    },
    2: {
        "summary": "Explains how a safe place must be nominated, which locations are acceptable and which are not, why drivers cannot invent one, the scan and photo required when leaving a parcel, and the ban on safe places for high-value, age-verified or expensive items.",
        "keywords": ["safe place", "nominated", "left safe", "porch", "neighbour", "parcel locker", "doorstep", "leave it anywhere", "high-value", "signature"],
        "questions": ["Can a customer nominate a safe place over the phone?", "Where am I allowed to leave a parcel?", "What do I do if the customer says just leave it anywhere?", "Can I leave a parcel worth about 200 pounds in a porch?", "What scan and photo do I need when using a safe place?"],
    },
    3: {
        "summary": "Defines the proof of delivery record and its parts, the standard for signatures and printed names, when photos are needed, how to handle recipients who are not the customer, what to do when scans fail to sync and how dispatchers spot-check PODs.",
        "keywords": ["POD", "proof of delivery", "signature", "geotag", "named recipient", "sync", "duplicate record", "spot check", "handheld", "printed name"],
        "questions": ["What must a proof of delivery include?", "Can I sign for a customer?", "What do I do if my scans will not sync?", "How many PODs does a dispatcher check each week?", "What should I record if a neighbour takes the parcel?"],
    },
    4: {
        "summary": "Covers recording damage where it is found, moving damaged parcels to the quarantine shelf, the four photos needed, when a scuffed parcel can still be delivered, handling leaks and contaminated freight, and the weekly quarantine review with write-offs reconciled by finance.",
        "keywords": ["damaged parcel", "quarantine", "damage photos", "leaking", "spill tray", "repack", "write-off", "contents exposed", "scuffed box", "returns area"],
        "questions": ["Where do damaged parcels go at the depot?", "How many photos of the damage do I take?", "Can I still deliver a parcel with a scuffed box?", "What do I do with a leaking parcel?", "Who decides whether a damaged parcel is written off?"],
    },
    5: {
        "summary": "Explains when a parcel is treated as lost rather than missing in transit, the order of the physical search and who signs the search sheet, what an investigation records and who reviews it, what the customer is told and when, and the driver's written account.",
        "keywords": ["lost parcel", "missing in transit", "search sheet", "48 hours", "investigation", "claims desk", "wrong cage", "overspill area", "last scan"],
        "questions": ["When is a parcel officially lost?", "Where do we search first?", "How quickly must the customer be contacted?", "What details go into a lost parcel investigation?", "Am I in trouble if the last scan was on my van?"],
    },
    6: {
        "summary": "Sets out who books a redelivery, the minimum notice, the free first reattempt and charges for later ones, the details to confirm on the call, same-day limits in Leeds, Saturday and depot collection options, and what happens if a booked redelivery fails.",
        "keywords": ["redelivery", "reattempt charge", "booking", "depot collection", "Saturday slot", "same-day", "postcode", "flat number", "working day"],
        "questions": ["Is the first redelivery free?", "How much notice does a customer need to give?", "Can we do a same-day redelivery in Hull or York?", "What details do I confirm when booking a redelivery?", "What if the customer cannot take a weekday delivery?"],
    },
    7: {
        "summary": "Explains that a cancellation only counts once it is recorded and the parcel physically stopped, the three scan-history cases, how to word the outcome to the customer, why refusals are logged separately, flagging repeat cancellers and the 4pm rule.",
        "keywords": ["cancellation", "stopped at depot", "already loaded", "refused", "return", "cage", "collection charge", "4pm", "scan history"],
        "questions": ["When is a cancellation actually cancelled?", "What if the van has already left?", "Is a refusal at the door the same as a cancellation?", "Can I just tell the driver on the radio?", "How are cancellations after 4pm treated?"],
    },
    8: {
        "summary": "Describes how complaints are logged, the three escalation levels and what triggers each, who calls the customer back and when, how to write the resolution, and how complaints about a driver or a whole route are shared.",
        "keywords": ["complaint", "escalation", "level one", "operations lead", "director", "callback", "ombudsman", "chargeback", "complaint log", "resolution"],
        "questions": ["When does a complaint go to the operations lead?", "Who calls the customer back?", "What should I write in the complaint log?", "Which words mean I must escalate?", "What happens if the complaint is about a driver?"],
    },
    9: {
        "summary": "A call-handling script for late parcels: finding the consignment, reading the last scan and route, giving realistic windows, explaining next steps without blaming anyone, calming an angry caller with a small number of options and closing with a named callback.",
        "keywords": ["late parcel", "delay enquiry", "script", "consignment number", "last scan", "time window", "callback", "angry customer", "depot collection"],
        "questions": ["What do I ask for first when someone rings about a late parcel?", "What do I say if the parcel is on the van?", "What if it has not been scanned onto a van?", "How do I calm an angry caller?", "Can I say someone will call them back?"],
    },
    10: {
        "summary": "Explains when delay messages go out, why they come from templates, the wording of the delay SMS and the missed-day message, rules for business and account customers, the 8pm cut-off, logging each message and answering customer replies.",
        "keywords": ["delay message", "SMS template", "missed day", "90 minutes", "two-hour window", "business customer", "service-level agreement", "8pm", "depot inbox"],
        "questions": ["When do we send a delay text?", "What does the standard delay SMS say?", "Can I send a delay message after 8pm?", "Who sends messages to account customers?", "How quickly must we answer a customer's reply?"],
    },
    11: {
        "summary": "Explains how the handheld ETA is worked out and why it is optimistic, how much time to add per stop in urban and suburban areas, when to radio the dispatcher, the rule against quoting an old figure and when repeat lateness becomes a scheduling issue.",
        "keywords": ["ETA", "recalculate", "stops remaining", "running late", "radio dispatcher", "time window", "route plan", "45 minutes", "sanity-check"],
        "questions": ["Can I trust the ETA on the handheld?", "How much time should I add for each stop left?", "When do I radio the dispatcher about a late finish?", "Can I quote a time I worked out an hour ago?", "When is lateness a scheduling problem rather than a driver problem?"],
    },
    12: {
        "summary": "Covers the 5am decision to suspend routes in snow and ice, texting customers by 7am and scanning parcels as held, using gritted roads and dropping rural stops, pausing tail lifts in high wind, salting the yard and the no-blame rule for stopping.",
        "keywords": ["snow", "ice", "severe weather", "suspended routes", "held parcel", "gritting", "high wind", "tail lift", "40mph gusts", "unsafe conditions"],
        "questions": ["Who decides to suspend routes and at what time?", "What do we scan parcels as when routes are suspended?", "Which stops get dropped first in bad weather?", "When are tail lift deliveries paused?", "Am I penalised for stopping when conditions are unsafe?"],
    },
    13: {
        "summary": "Covers the early-morning traffic check on named roads, rerouting mid-shift with the map book, adjusting route plans for long-term roadworks, dropping low-priority stops when a closure costs more than 45 minutes, the traffic delay message and the 20-minute stationary rule.",
        "keywords": ["traffic", "road closure", "roadworks", "reroute", "M62", "York ring road", "priority stops", "delay message", "stuck in traffic"],
        "questions": ["Which roads are checked before 6:30am?", "What do I do if a closure adds more than 45 minutes?", "Which stops are dropped first?", "What reason do we give customers for a traffic delay?", "How long can I sit stationary before ringing the depot?"],
    },
    14: {
        "summary": "Outage procedure: checking the router and telling the operations lead, switching to paper mode after 15 minutes, using the 6am route sheets as the record, the paper enquiry sheet, resyncing and entering paper records with initials, and the rules on releasing and confirming parcels.",
        "keywords": ["internet down", "offline", "outage", "paper mode", "paper manifest", "fallback", "sync handhelds", "manual entry", "router lights"],
        "questions": ["What do I do when the internet goes down?", "When do we switch to paper?", "How are paper records entered once we are back online?", "Can I confirm a delivery without a scan?", "Where is the fallback plan kept?"],
    },
    15: {
        "summary": "Explains how to answer the depot phone, radio protocol and channel use, how to open a call to a customer, avoiding arguments on air or in front of customers, limits on personal and mobile phone use, and who owns the follow-up after a call.",
        "keywords": ["phone", "radio", "three rings", "channel 1", "route code", "call etiquette", "hands-free", "follow-up", "dispatch window"],
        "questions": ["How should I answer the depot phone?", "Which radio channel do drivers use?", "How long should a radio message be?", "What do I say when I call a customer?", "Who owns the follow-up after a call?"],
    },
    16: {
        "summary": "Covers the Friday timesheet deadline and what to record, overtime approval and the emergency exception, 15-minute rounding, unpaid breaks, the 20th pay run cut-off, the two-week window for hour disputes and how weekend overtime is offered.",
        "keywords": ["timesheet", "overtime", "Friday 4pm", "rounding", "unpaid break", "payroll", "20th cut-off", "unpaid waiting", "rota"],
        "questions": ["When are timesheets due?", "Do I need approval before working overtime?", "How do I record a 7:52 start?", "How long is a break and is it paid?", "When is the cut-off for the monthly pay run?"],
    },
    17: {
        "summary": "Explains where the fuel card lives, nominated stations and the emergency exception, what goes in the fuel log, the PIN and mileage at the pump, reporting a lost card, handing in receipts, mileage mismatches and the ban on personal fuel.",
        "keywords": ["fuel card", "fuel log", "nominated station", "PIN", "mileage", "lost card", "receipts", "odometer", "personal fuel"],
        "questions": ["Where should the fuel card be kept?", "Can I fill up at any station?", "What do I write in the fuel log?", "What do I do if I lose the fuel card?", "What if the mileage at the pump does not match the odometer?"],
    },
    18: {
        "summary": "Roadside breakdown procedure: getting to a safe place, calling the depot before the recovery company, the details to give, no roadside repairs beyond a wheel, keeping parcels locked up, arranging load transfer and recording the timings for finance.",
        "keywords": ["breakdown", "roadside", "recovery", "hard shoulder", "hazards", "load transfer", "999", "van registration", "unattended vehicle"],
        "questions": ["Who do I call first when the van breaks down?", "Where should I wait while the van is recovered?", "Can I fix the van at the roadside?", "What happens to the parcels while the van is recovered?", "What if I break down in a live lane?"],
    },
    19: {
        "summary": "Accident procedure: reporting immediately even for a minor bump, scene actions and exchanging details, not admitting fault, the same-day report form, roadworthiness and injury reporting, the 48-hour debrief, insurance handled by the operations lead, photos, dashcam and near misses.",
        "keywords": ["accident", "collision", "incident report", "insurance", "dashcam", "near miss", "witness", "999", "accident book"],
        "questions": ["Do I report a bump with no damage?", "What do I do at the scene of an accident?", "Should I admit fault?", "Who contacts the insurers?", "What happens to the dashcam footage?"],
    },
    20: {
        "summary": "Manual handling rules: when to get help or a trolley, the 25kg and 50kg thresholds and two-person lifts, lifting and loading technique with heavy items low and against the bulkhead, keeping the floor clear, gloves and safety shoes, and reporting a strain.",
        "keywords": ["manual handling", "lifting", "25kg", "two-person lift", "sack trolley", "loading", "bulkhead", "strain", "accident book", "team lift"],
        "questions": ["How heavy is too heavy to lift on my own?", "How should I load heavy items in the van?", "What footwear do I need in the warehouse?", "What do I do if I feel a strain?", "Where are the trolleys kept?"],
    },
    21: {
        "summary": "Covers the standard uniform issue and when it is replaced, when uniform and the hi-vis vest must be worn, the safety shoe rule, PPE for specific jobs, appearance restrictions including slogans and jewellery, and what to wear on a customer site.",
        "keywords": ["uniform", "PPE", "hi-vis", "safety shoes", "gloves", "torch", "appearance", "jewellery", "replacement"],
        "questions": ["What uniform am I issued?", "When must I wear a hi-vis vest?", "Can I wear trainers in the warehouse?", "What PPE do I need for a damaged or leaking parcel?", "What jewellery can I wear on the round?"],
    },
    22: {
        "summary": "Holiday and absence rules: booking through the administrator with notice periods, the leave year and carry-over limit, how many drivers can be off and which route pairs are restricted, the cover order including agency drivers, the rota board, sickness reporting and peak week refusals.",
        "keywords": ["holiday", "annual leave", "booking", "four weeks notice", "carry-over", "route cover", "agency driver", "rota board", "sickness"],
        "questions": ["How much notice do I give for holiday?", "How many drivers can be on leave at once?", "Who covers my route while I am off?", "Can I carry leave into next year?", "How do I report sickness?"],
    },
    23: {
        "summary": "A day-by-day plan for a new starter: day one induction, building tour and paperwork, day two warehouse and depot, day three route shadow, day four systems and paper fallback, day five review and handbook quiz, with the rule against working alone in week one.",
        "keywords": ["onboarding", "first week", "induction", "new starter", "route shadow", "driver handbook", "licence check", "training record", "day one"],
        "questions": ["Where does a new starter go on day one?", "What paperwork is completed on day one?", "When is a new driver allowed to drive?", "What is covered on day four?", "Does anyone drive or work the counter alone in week one?"],
    },
    24: {
        "summary": "Explains route-specific sign-off by the operations lead or a buddy driver, the three parts of the sign-off, notes on the route card copied to the depot folder, the refresher after eight weeks off a route, the shorter agency version and reviewing the route card after repeated misses.",
        "keywords": ["sign-off", "route familiarisation", "buddy", "route card", "refresher", "agency driver", "solo day", "eight weeks", "route cover"],
        "questions": ["Who can sign me off on a route?", "What does route sign-off involve?", "What happens if I have not driven a route for two months?", "What do agency drivers get on a new route?", "What if I keep missing the same stop?"],
    },
    25: {
        "summary": "Covers who holds the depot keys and the key safe code, what drivers carry, signing keys out on the key board, why a lost depot key means changing the lock, fob and alarm code rules, and the order of checks for the last person out.",
        "keywords": ["keys", "fobs", "key safe", "key board", "alarm code", "lost keys", "roller shutter", "opening up", "closing down"],
        "questions": ["Who holds the depot keys?", "Should drivers carry depot keys?", "What happens if a depot key is lost?", "Who is given the alarm code?", "What does the last person out check?"],
    },
    26: {
        "summary": "Depot security rules covering opening and closing routines, the alarm and monitoring response, CCTV retention, visitor signing in and contractor escorting. Includes what to do if something looks wrong on arrival.",
        "keywords": ["depot security", "alarm setting", "unset alarm", "opening procedure", "closing check", "break-in", "CCTV footage", "keyholder list", "visitor badge", "roller shutter"],
        "questions": ["What is the opening procedure when I arrive at the depot?", "Who does the alarm monitoring company ring first?", "How long is CCTV footage kept and who can export it?", "What should I do if I find a door forced or see damage?", "Can I prop the roller shutter open for a delivery?"],
    },
    27: {
        "summary": "Opening hours and daily routine at the Leeds depot, including the early van departures, counter and collections cut-off, warehouse shifts, trunk arrival times, dispatch desk cover and yard parking.",
        "keywords": ["Leeds depot", "opening hours", "Saturday hours", "bank holiday", "counter times", "collection cut-off", "route sheets", "trunk arrival", "dispatch desk", "yard parking"],
        "questions": ["What time does the Leeds depot open and close?", "When is the last time I can bring in a collection at Leeds?", "What time do the Hull and York trunks arrive?", "Who answers the phone after 6pm?", "Is the Leeds depot open on Sundays and bank holidays?"],
    },
    28: {
        "summary": "Access rules for the Hull depot yard and loading bay, including the side street entrance, gate code, shutter dimensions, reversing rules, customer collection point and flooding in heavy rain.",
        "keywords": ["Hull depot", "yard access", "gate code", "loading bay", "roller shutter height", "goods door", "reverse in", "customer collection", "tyre neighbour", "flooding"],
        "questions": ["Where do I enter the Hull depot yard from?", "How wide and how high is the roller shutter?", "How many vans fit on the Hull loading bay at once?", "Where should a customer wait for a collection?", "What do I do if the yard floods?"],
    },
    29: {
        "summary": "York depot access and the restrictions inside the city, covering pedestrianised loading windows, bar wall gate limits, permit zones, the shared yard with the print shop and the shorter counter hours.",
        "keywords": ["York depot", "pedestrianised streets", "loading window", "bar walls", "Micklegate Bar", "Bootham Bar", "permit zone", "print shop", "counter hours", "park and ride"],
        "questions": ["When can I drive into the pedestrianised streets in York?", "Will the van fit through the bar walls with a roof rack?", "How long can I stop in a residents' permit zone?", "What time does the York counter close?", "Where do late York collections go?"],
    },
    30: {
        "summary": "Leeds city centre delivery notes: the main loading bays and their time limits, service yard access, difficult areas such as the university and Headingley, the ring road, and the Christmas market closures.",
        "keywords": ["Leeds city centre", "loading bays", "Vicar Lane", "Call Lane", "Greek Street", "Victoria Gate service yard", "university area", "Headingley", "ring road", "Christmas market"],
        "questions": ["Where are the loading bays in Leeds city centre and how long do I get?", "What do I need to get into the Victoria Gate service yard?", "Why is the university area slow in the morning?", "How should I deliver in Headingley and Hyde Park?", "What happens to my route during the Christmas market?"],
    },
    31: {
        "summary": "Hull delivery notes by area: easy west side rounds, the old town and Fruit Market, the east side, river crossings and bridge lifts, retail park service roads, hospital deliveries and snow clearing order.",
        "keywords": ["Hull areas", "west side", "Anlaby", "Hessle", "Willerby", "old town", "Fruit Market", "east side", "crossing the river", "snow"],
        "questions": ["How long does a bridge lift hold up traffic in Hull?", "When are the Fruit Market loading bays free?", "How much time should I allow between a west Hull stop and an east Hull stop?", "Where do I take a delivery to Hull Royal Infirmary?", "Which areas get cleared first in snow?"],
    },
    32: {
        "summary": "York delivery notes by district, with access details for the railway station and both university campuses, streets that flood, and extra time needed in tourist season and at the Christmas market.",
        "keywords": ["York areas", "Fulford", "Acomb", "Holgate", "station parcel office", "university campus", "St Nicholas Avenue", "flooding", "tourist season", "Christmas market"],
        "questions": ["Where do I take a parcel for York railway station?", "Which York streets flood in wet winters?", "Where are the university goods entrances?", "How much extra time should I allow in tourist season?", "What closes in York for the Christmas market?"],
    },
    33: {
        "summary": "How pricing works: size bands and per-kilo rates, the list of surcharges, quote validity and written confirmation, account rates, discounts and when a pricing question goes to the operations lead.",
        "keywords": ["pricing", "rate card", "surcharges", "Saturday delivery", "timed before 10am", "redelivery charge", "quote validity", "VAT", "account rates", "discount"],
        "questions": ["Which surcharges apply to a job?", "How long is a quote to a new customer valid?", "Can I give a customer a discount?", "Who sets rates for account customers?", "What do I say when a customer says a competitor is cheaper?"],
    },
    34: {
        "summary": "Cash on delivery rules: only approved customers, collecting the exact amount, giving a receipt, keeping cash in the tin, checking the float and reconciling the cash against the manifest each day.",
        "keywords": ["cash on delivery", "COD", "exact amount", "receipt book", "failed COD", "cash tin", "float check", "reconciliation", "cash shortage", "card at the door"],
        "questions": ["Can a customer pay by card at the door?", "What do I do if the customer cannot pay?", "Where do I keep the cash during my shift?", "What happens if the cash does not match the manifest?", "Can I take the cash tin home overnight?"],
    },
    35: {
        "summary": "Rules for chilled, frozen and short-life goods: temperature ranges, loading the chiller, logger checks, delivery windows, quarantine after an excursion and the weekly cleaning schedule.",
        "keywords": ["perishables", "chilled goods", "frozen goods", "2 to 8 degrees", "minus 18", "chiller compartment", "temperature logger", "excursion", "quarantine", "short-life"],
        "questions": ["What temperature should chilled and frozen goods be kept at?", "What do I do if the logger shows an out-of-range reading?", "Can I leave frozen or chilled goods in a safe place?", "How quickly must perishables be delivered?", "What do I do if the chiller is too warm when I load?"],
    },
    36: {
        "summary": "Fragile handling from packing to handover: individual wrapping, cushioning, van position, checking the box with the customer and keeping packaging for a damage claim.",
        "keywords": ["fragile", "cushioning", "FRAGILE marking", "parcel rack", "rattle", "crushed corner", "damage claim", "photos", "packaging", "safe place"],
        "questions": ["How should a fragile parcel be packed?", "Where do fragile parcels go in the van?", "Can a fragile parcel be left in a safe place?", "What do I do if the box rattles or is crushed?", "What should I keep if there is a damage claim?"],
    },
    37: {
        "summary": "Rules for high-value consignments: the red label and value threshold, the lockable cage, when two people are needed, checking the recipient, the evidence recorded and the one-hour reporting deadline.",
        "keywords": ["high-value", "red label", "500 pounds", "passports", "lockable cage", "two-person rule", "face to face", "signature", "neighbour", "cage key"],
        "questions": ["What counts as a high-value parcel?", "Can a neighbour sign for a high-value parcel?", "When do I need a second person for a delivery?", "Who holds the key to the cage?", "How soon must I report a loss or damage?"],
    },
    38: {
        "summary": "Handover and tracking rules for partner carriers: outbound scans and signatures, entering the tracking number, checking inbound counts, using the trade desk and raising a trace after 48 hours.",
        "keywords": ["third-party carrier", "partner carrier", "handover sheet", "tracking number", "trade desk", "short delivery", "damage note", "trace", "48 hours", "carrier invoice"],
        "questions": ["What must a carrier sign when they collect a parcel?", "What if the carrier's tracking system is down?", "Who do I ring about a tracking query?", "When do I raise a trace on an overdue parcel?", "What do I do if the inbound count is short?"],
    },
    39: {
        "summary": "Trunk transfer arrangements between the three depots: departure times, how freight is scanned and labelled, the transfer sheet checks at each end and what trunk vans are allowed to carry.",
        "keywords": ["depot transfer", "trunk run", "trunk times", "transfer sheet", "trunk lane", "destination depot code", "missing in transit", "scans", "cancelled trunk", "direct van"],
        "questions": ["What time does the Leeds to Hull trunk leave?", "How does freight get from Hull to York?", "How many scans should a transfer have?", "What can be carried on a trunk van?", "What happens if freight misses the trunk?"],
    },
    40: {
        "summary": "What to do with lost property found in a van, cage, yard or counter: where it goes, how it is logged and stored, how long it is kept and what happens to documents and ID.",
        "keywords": ["lost property", "lost property box", "found item", "log sheet", "safe", "property inside a parcel", "30 days", "disposal", "lost phone", "hand in at end of shift"],
        "questions": ["Where do I put something I find in the van?", "How long do we keep unclaimed lost property?", "A customer says they left a phone — what do I check?", "What happens to documents and ID that are handed in?", "What if I find a customer's property inside a parcel?"],
    },
    41: {
        "summary": "Day-to-day data protection: what customer data we hold, collecting only what is needed, screen and paper handling, POD photos, breach reporting and the retention periods for each record type.",
        "keywords": ["GDPR", "data controller", "personal data", "data minimisation", "paper manifest", "shredding", "subject access", "data breach", "retention", "six years"],
        "questions": ["What do I do if a handheld is lost?", "How long do we keep consignment records and PODs?", "Can I keep a delivery photo on my personal phone?", "What customer details can I give out over the radio?", "Can we delete a customer's data when they ask?"],
    },
    42: {
        "summary": "How to handle a subject access request: recognising one, logging it, meeting the one-month deadline, searching the right systems, redacting other people's data and when a fee is allowed.",
        "keywords": ["subject access request", "SAR", "personal data request", "one month deadline", "extension", "operations lead", "complaint log", "redaction", "third-party data", "fee"],
        "questions": ["Does this customer message count as a subject access request?", "How long do we have to respond to a request?", "Which systems do I search for the data?", "Can we charge a fee for a request?", "What must be redacted before we send the response?"],
    },
    43: {
        "summary": "The dispatch desk handover at 2pm and 6pm: what the outgoing dispatcher must cover, how the handover sheet is filled in and read back, and what gets escalated to the operations lead.",
        "keywords": ["shift handover", "dispatch desk", "handover sheet", "2pm", "6pm", "routes still out", "unscanned parcel", "callback", "van tracker", "escalation"],
        "questions": ["What time does the dispatch desk change hands?", "What must be covered in the handover?", "What if the van tracker disagrees with the sheet?", "Who owns a customer callback at handover?", "How long are handover sheets kept?"],
    },
    44: {
        "summary": "The end-of-day reconciliation: counting parcels against the manifest, checking cash, running the exception report for scans, checking vans back in, and what to do with anything unaccounted for.",
        "keywords": ["end of day", "reconciliation", "parcel count", "cash count", "COD tin", "exception report", "scan out of sequence", "vans back in", "unaccounted", "7pm"],
        "questions": ["What four things are reconciled at the end of the day?", "What does unaccounted mean for a parcel?", "What do I do if the cash does not match the manifest?", "What if a van is not back by 7:30pm?", "What is a scan out of sequence?"],
    },
    45: {
        "summary": "Stock counting at the depots: the monthly count on the first Tuesday, weekly spot checks, how discrepancies are handled, the returns shelf, reorder levels and approval of adjustments.",
        "keywords": ["stock count", "first Tuesday", "spot check", "count sheet", "5 per cent discrepancy", "returns shelf", "reorder level", "packaging stock", "stock adjustment", "shrinkage"],
        "questions": ["When is the monthly stock count?", "What counts as stock rather than customer parcels?", "What happens to parcels left on the returns shelf?", "When do we reorder packaging?", "Who approves a stock adjustment and what reason is needed?"],
    },
    46: {
        "summary": "Ordering and using packaging: the fortnightly central order, the standard stock list, choosing and taping boxes, rules on reused boxes, where supplies are stored and personal use.",
        "keywords": ["packaging order", "box sizes", "double-wall box", "bubble wrap", "fragile tape", "H pattern", "over-boxing", "reused boxes", "supply rack", "personal use"],
        "questions": ["When is packaging ordered and who orders it?", "Which box size should I use?", "How should a box be taped?", "Can I reuse an old box?", "Can I take packaging home for personal use?"],
    },
    47: {
        "summary": "Troubleshooting the label printer at the dispatch desk: the five common faults, blank or faint labels, stuck print jobs, and the manual label fallback when the printer is dead.",
        "keywords": ["label printer", "printer fault", "power brick", "label roll", "test label", "print queue", "spooler", "blank labels", "faint print", "manual label"],
        "questions": ["Why are my labels printing blank?", "How do I clear a stuck print job?", "Labels are printing faintly — what do I do?", "What do I do if the printer is dead and there is no spare?", "Where is the spare printer kept?"],
    },
    48: {
        "summary": "How routes are planned the evening before: the sorting order, priority bands, time windows, stop targets by area, when drivers may reorder stops and how live re-planning and the swing list work.",
        "keywords": ["route planning", "route sheet", "priority order", "time window", "stops per route", "reordering stops", "ETA", "live re-planning", "swing list", "cut route"],
        "questions": ["What order are stops planned in?", "How many stops should a route have?", "Can I change the order of my stops?", "What happens to the rest of a route when a van breaks down?", "What is the swing list used for?"],
    },
    49: {
        "summary": "Loading the van: reverse delivery order, where heavy, fragile, chilled and high-value items go, spreading weight across the axle, securing the load and what to do if the route is overloaded.",
        "keywords": ["van loading", "load order", "reverse delivery order", "heavy items low", "fragile rack", "chiller", "cage", "payload", "3.5 tonne van", "axle weight"],
        "questions": ["Which parcels go in first when I load?", "Where do heavy items go in the van?", "How much can a 3.5-tonne van carry?", "What do I do if my route is overloaded?", "Who signs the load sheet?"],
    },
    50: {
        "summary": "The daily walkaround vehicle check: what to inspect on tyres, lights, fluids, tail lift and equipment, how defects are recorded and reported, and the extra checks needed in winter.",
        "keywords": ["walkaround check", "vehicle check", "tyres", "lights", "fluids", "tail lift", "defect", "winter checks", "screen wash", "tyre tread"],
        "questions": ["What do I check on the van before my first delivery?", "What do I do if I find a safety defect?", "When are the walkaround sheets handed in and how long are they kept?", "What extra checks are needed in winter?", "Can I sign the sheet without doing the check?"],
    },
    51: {
        "summary": "Explains what counts as a vehicle defect, sorts defects into red, amber and green groups, and sets out how drivers report them. A red defect is a prohibition: the van stays in the yard, the load is transferred and recovery is arranged. Also covers Monday reviews of the defect book and repeat defects.",
        "keywords": ["vehicle defect", "red defect", "amber defect", "green defect", "defect book", "defect sheet", "prohibition", "unsafe van", "warning light", "off the road"],
        "questions": ["What counts as a red defect and can the van still be driven?", "How do I report a defect and who do I tell?", "What happens if the same van keeps having defects?", "Is it okay to drive a defective van to the garage?", "What do I do if a customer reports a brake light is out?"],
    },
    52: {
        "summary": "Sets the standard for keeping the van clean inside and out, with an end of shift routine, a weekly wash and extra winter work. Covers food, drink and smoking rules, what must not be left in the cab, reporting spills and the weekly check sheet.",
        "keywords": ["van cleanliness", "cab housekeeping", "clean the van", "wash the van", "valet", "spill", "smell", "smoking in the van", "check sheet", "chiller"],
        "questions": ["What do I have to clean at the end of my shift?", "How often should the van be washed and what does the weekly wash include?", "Can I eat or smoke in the van?", "What should I do about a stain or smell in the van?", "What happens if the van fails the weekly check twice in a month?"],
    },
    53: {
        "summary": "Covers how drivers should behave at the customer's door, from knocking and waiting to greeting the customer and handling complaints. Also sets rules on tips and gifts, mobile phone use, filming and what to do if a customer is aggressive or threatening.",
        "keywords": ["driver conduct", "doorstep behaviour", "customer service", "knock and wait", "two minutes", "aggressive customer", "tips", "gifts", "hands-free phone", "complaint at the door"],
        "questions": ["How long should I wait at the door before carding?", "What do I do if a customer is aggressive or threatening?", "Can I accept a tip or a cup of tea from a customer?", "Am I allowed to use my phone in front of a customer?", "What should I do if the customer complains about a delay or a missing parcel?"],
    },
    54: {
        "summary": "Sets out driving hours and break rules for van drivers under GB domestic rules, including the planned nine hour day, the 30 minute break, the maximum shift and driving limits, and what to do when tired. Also covers overtime approval and night trunk runs.",
        "keywords": ["driving hours", "breaks", "tiredness", "fatigue", "sleepy driving", "overtime", "night trunk", "timesheet", "domestic rules", "maximum shift"],
        "questions": ["How many hours can I drive before I must take a break?", "What counts as a proper break?", "What is the maximum shift length and driving time?", "What should I do if I feel sleepy on a route?", "Can I skip my break to finish early?"],
    },
    55: {
        "summary": "Defines a genuine delivery attempt and what it must include: arriving at the right address, knocking, waiting at least two minutes, trying the phone number and leaving a card. Covers flats, businesses, refusals, locked gates and why repeated so-called attempts are audited.",
        "keywords": ["delivery attempt", "failed delivery", "carded", "no answer", "reattempt", "drive-past", "refusal", "concierge", "buzzer", "locked gate"],
        "questions": ["What counts as a proper delivery attempt?", "How long do I wait at the door before I card a parcel?", "What do I do if it is a flat and nobody answers the buzzer?", "Is a refusal the same as a failed attempt?", "What if I cannot get through a locked gate?"],
    },
    56: {
        "summary": "Explains the different rules for business and residential deliveries, including delivering to reception or the mailroom, getting a signature from a named person, using opening hours, neighbour deliveries and shared post rooms. Also covers schools, hospitals, care homes and late evening calls.",
        "keywords": ["business delivery", "residential delivery", "reception", "mailroom", "signature", "neighbour", "post room", "opening hours", "school", "hospital"],
        "questions": ["Where should I deliver a parcel at a business address?", "Can I leave a parcel with a neighbour?", "What do I do if reception will not sign for a parcel?", "Can I deliver to a shared post room with no staff?", "Should I deliver to a residential address after 8pm?"],
    },
    57: {
        "summary": "Covers consignments with more than one parcel: checking the count against the manifest, telling the customer how many parcels there are, and what to do when one is missing. Also covers consignment labels showing the parcel count and booking oversized consignments as two jobs.",
        "keywords": ["multiple parcels", "consignment", "parcel count", "partial delivery", "missing parcel", "proof of delivery", "POD", "2 of 3", "oversized", "two trips"],
        "questions": ["How do I know how many parcels are in a consignment?", "What do I do if one parcel from a consignment is missing?", "Should I deliver part of a consignment if the rest is missing?", "What should the parcel labels show for a multi-parcel job?", "How is an oversized consignment that needs two trips booked?"],
    },
    58: {
        "summary": "Lists the fixed scan points from depot receipt to delivery, return or collection, and explains why every parcel must be scanned at the moment of the event. Covers failed scans, manual entry, damaged labels, duplicate scans and the 6pm exception report.",
        "keywords": ["scan points", "scan discipline", "missing scan", "geotag", "manual entry", "duplicate scan", "exception report", "tracking", "scan at the door", "label will not scan"],
        "questions": ["Where and when do I scan a parcel?", "What do I do if the label will not scan?", "Can I scan a whole cage at once to save time?", "Who corrects a duplicate or wrong scan?", "What is the exception report and when does it run?"],
    },
    59: {
        "summary": "Gives quick fixes for common handheld scanner faults: a frozen screen, a scanner that will not read, a flat battery, no signal and a failed sync. Also covers lost or damaged devices, the data breach question and swapping out a handheld that keeps failing.",
        "keywords": ["handheld scanner", "scanner faults", "frozen screen", "reboot", "battery flat", "no signal", "sync failed", "manual entry", "lost handheld", "data breach"],
        "questions": ["My handheld screen is frozen, what do I do?", "The scanner will not read the label, how do I fix it?", "What should I do if the handheld has no signal?", "What do I do if the sync fails at the end of the shift?", "What happens if I lose or damage the handheld?"],
    },
    60: {
        "summary": "Explains how to handle a booked returns collection from a customer, including checking the paperwork, inspecting the item, noting damage, getting a signature and keeping returns in a separate labelled cage. Also covers holding times at the depot and what to do without a booking.",
        "keywords": ["returns collection", "collect from customer", "returns label", "RETURNS cage", "damaged item", "collection receipt", "five working days", "high value", "no booking", "return to shipper"],
        "questions": ["What do I check before collecting a return from a customer?", "What do I do if the customer has no returns label?", "How should returns be stored at the depot?", "How long are returns kept before they go back to the shipper?", "Can I collect a return if the customer has not booked one?"],
    },
    61: {
        "summary": "Covers returning a parcel to the sender: when a return starts after 7 days, the dispatcher's check of the delivery history, scanning and labelling, telling the shipper, who pays return carriage and the 14 day deadline before disposal. Also covers perishables and the Friday shelf check.",
        "keywords": ["return to sender", "RTS", "held 7 days", "shipper notified", "return carriage", "disposal", "perishables", "returns cage", "redelivery", "returns shelf"],
        "questions": ["When does a parcel get returned to sender?", "Who pays for return carriage?", "How long does the shipper have to collect or arrange redelivery?", "What happens to perishable returns?", "What checks are done before a return is booked?"],
    },
    62: {
        "summary": "Explains how a customer collects a parcel from the Leeds, Hull or York depot, including confirming the depot and hours, the photo ID rule, giving a collection reference and the two hour ready time. Also covers the 7 day hold, day 5 reminder, high value items and cash on delivery.",
        "keywords": ["collect from depot", "customer collection", "photo ID", "collection reference", "counter hours", "uncollected parcel", "returned to sender", "cash on delivery", "depot collection", "collection sheet"],
        "questions": ["What does a customer need to bring to collect a parcel?", "How soon will a parcel be ready for collection?", "How long is a parcel held at the depot before it goes back?", "What happens if the customer is collecting for someone else?", "Do cash on delivery parcels get paid at the counter?"],
    },
    63: {
        "summary": "Sets counter service standards for depot staff: acknowledging customers within 30 seconds, greeting, asking for the consignment number or postcode, checking ID and keeping paperwork ready. Also covers explaining charges, handling angry customers and reconciling cash at the end of the day.",
        "keywords": ["counter service", "reception standards", "acknowledge customer", "30 seconds", "consignment number", "postcode", "ID check", "receipt", "angry customer", "cash reconciliation"],
        "questions": ["How quickly should a customer at the counter be acknowledged?", "What details should I ask a customer for at the counter?", "When do I need to ask for ID?", "How should I handle an angry customer at the counter?", "What has to be done at the end of the day at the counter?"],
    },
    64: {
        "summary": "Explains what to do when a shipper's goods are not ready for collection, including the 10 minute wait, calling the shipper and telling the dispatcher. Covers missing paperwork, loads that cannot be handled safely, weekly review of missed collections and recording unpaid waiting time.",
        "keywords": ["missed collection", "failed pickup", "goods not ready", "waiting time", "rebooking", "shipper contact", "tail lift", "unpaid waiting", "paperwork missing", "collection refused"],
        "questions": ["How long do I wait if the goods are not ready?", "What happens after a collection is recorded as missed?", "What if the paperwork is missing but the goods are ready?", "Can I refuse a collection I cannot load safely?", "How is waiting time recorded on the timesheet?"],
    },
    65: {
        "summary": "Covers receiving inbound freight at the warehouse from a trunk, a carrier or a shipper drop-off, including counting against the sheet, signing only for what is received, photographing damage and quarantining broken parcels. Also covers scanning in within 30 minutes and clearing the bay.",
        "keywords": ["inbound receiving", "goods in", "trunk", "carrier manifest", "short count", "damage", "quarantine", "scan in", "receiving bay", "discrepancy"],
        "questions": ["What do I check before signing for an inbound delivery?", "How do I sign if the count is short or parcels are damaged?", "Where do leaking or broken parcels go?", "How quickly must received parcels be scanned in?", "Who do I report a discrepancy to?"],
    },
    66: {
        "summary": "Explains put-away by destination depot, route and cage, and why every parcel must be scanned to its bay so the system knows where it is. Covers bay label standards, cage labelling, the end of shift walk and the weekly location accuracy audit.",
        "keywords": ["put-away", "bay allocation", "bay labels", "location accuracy", "cage labels", "lost parcel", "wrong bay", "scan to bay", "warehouse audit", "aisle"],
        "questions": ["How do I decide which bay a parcel goes in?", "What do the bay labels need to look like?", "What do I do if the scanner is down during put-away?", "How is location accuracy checked?", "What happens if a cage is left in the aisle?"],
    },
    67: {
        "summary": "Covers care and control of cages and totes: the monthly depot count, tagging cages with broken wheels, stacking limits and the rule against taking cages off site. Also covers weekly reconciliation with trunk sheets, cleaning and reporting damaged equipment.",
        "keywords": ["cages", "totes", "equipment care", "cage count", "missing cages", "stacking", "broken wheel", "reconciliation", "cleaning cages", "damaged equipment"],
        "questions": ["How high can totes be stacked?", "What do I do with a cage that has a broken wheel?", "Can I take a cage to a customer site?", "How often are cage counts checked?", "How are cages cleaned?"],
    },
    68: {
        "summary": "Sets the rules for handling pallets and using tail lifts: weights, pallet trucks, pre-use checks on the lift, safe loading and delivery positions. Also covers two-person delivery for heavy items, refusing unsuitable surfaces such as gravel or slopes, and what to do if the lift fails.",
        "keywords": ["pallets", "tail lift", "heavy goods", "pallet truck", "two-person delivery", "250kg", "1000kg", "gravel drive", "loading", "tail lift failure"],
        "questions": ["How heavy can a pallet be before it needs two people?", "What checks do I do before using the tail lift?", "Can I deliver a pallet onto a gravel drive or a slope?", "Where should I stand when loading a pallet onto the tail lift?", "What do I do if the tail lift fails mid-delivery?"],
    },
    69: {
        "summary": "Walks through the laminated opening and closing checklists, from disarming the alarm and checking fire exits to locking the roller shutter and setting the alarm. Covers the pre-departure checks, the 6:30am signature and what to do if a driver is still out at closing.",
        "keywords": ["opening checklist", "closing checklist", "lock up", "alarm", "keys", "chiller temperature", "fire exits", "6:30am", "handover", "unsigned sheet"],
        "questions": ["What are the opening steps for the depot?", "What must be checked before the first van leaves?", "What is on the closing checklist?", "What do I do if a driver is still out at closing time?", "What happens if the checklist sheet is not signed?"],
    },
    70: {
        "summary": "Gives the fire and evacuation rules for the three depots, including where each assembly point is, what to do when the alarm sounds and the fire marshal's sweep. Covers keeping exits clear, extinguisher checks, hot work permits and the smoking point.",
        "keywords": ["fire safety", "evacuation", "assembly point", "fire marshal", "fire exit", "extinguisher", "alarm", "hot work", "smoking", "roll call"],
        "questions": ["Where is the assembly point at each depot?", "What should I do when the fire alarm sounds?", "Who sweeps the building during an evacuation?", "When can I go back inside after evacuating?", "Who can do hot work such as welding in the depot?"],
    },
    71: {
        "summary": "Explains first aid arrangements at each depot: the trained first aider on every shift, the kit by the office door and the accident book. Covers treating and recording minor injuries, calling 999 for serious ones, reporting injuries to the public and why nobody is disciplined for reporting.",
        "keywords": ["first aid", "injury", "accident book", "first aider", "999", "cut", "strain", "serious injury", "public injury", "reporting an accident"],
        "questions": ["Who is the first aider on my shift?", "What do I do if someone has a serious injury?", "Where is the accident book and what goes in it?", "Do I need to report an injury to a member of the public?", "Will I get into trouble for reporting an injury?"],
    },
    72: {
        "summary": "Sets out how lone working is planned and managed on early openings, late closings, rural routes and weekend collections. Covers telling someone where you are, the two hourly check-in, what lone workers must not do, personal alarms and responding to an aggressive visitor.",
        "keywords": ["lone working", "working alone", "check-in", "early opening", "late closing", "rural route", "personal alarm", "risk assessment", "safety", "aggressive visitor"],
        "questions": ["What must I do before I start working alone?", "How often do I check in when working alone?", "What should lone workers not do at a customer's property?", "What do I do if someone aggressive turns up while I am alone?", "Where are the personal alarms kept?"],
    },
    73: {
        "summary": "Explains what the van tracker records and the thresholds that trigger a review, such as speeding, harsh braking, harsh acceleration and long idling. Covers coaching steps, speed limits including the 5mph yard limit, how long telematics data is kept and fuel-efficient driving.",
        "keywords": ["telematics", "tracker", "speeding", "harsh braking", "harsh acceleration", "idling", "driving standards", "yard speed limit", "coaching", "fuel efficiency"],
        "questions": ["What does the tracker record and what triggers a review?", "What happens after a single telematics event?", "What is the speed limit in the depot yard?", "How long is telematics data kept?", "What driving style counts as fuel-efficient?"],
    },
    74: {
        "summary": "Explains what happens when a speeding or parking penalty arrives for a company vehicle: the administrator logs it, the driver is identified and told within two days, and the notice is transferred. Covers parking ticket appeals, repeat tickets, clean air zone charges and the monthly penalty log.",
        "keywords": ["penalty notice", "speeding fine", "parking ticket", "PCN", "appeal", "points", "notice transferred", "congestion charge", "penalty log", "double yellow"],
        "questions": ["What happens when a speeding notice arrives at the depot?", "Who pays a parking ticket incurred while delivering?", "How do I appeal a parking ticket?", "What happens if I get three parking tickets in a quarter?", "Who pays clean air zone and congestion charges?"],
    },
    75: {
        "summary": "Explains how clean air zone charges in Leeds and York are handled: checking the current rules monthly, confirming whether a van is exempt or chargeable and checking hire vehicles before city centre use. Covers paying from the depot account, coding costs to routes, passing charges to customers and the zone map.",
        "keywords": ["clean air zone", "congestion charge", "daily charge", "Euro 6", "exempt", "hire van", "zone map", "city centre", "charging zone", "vehicle checker"],
        "questions": ["Which depots have clean air zone charges?", "How do I know if a hire van will be charged?", "Who pays the clean air zone charge?", "Do customers see the charge as a separate cost?", "What should I do if a charge notice arrives for a vehicle we thought was exempt?"],
    },
    76: {
        "summary": "Explains what counts as a claimable expense, what does not, how mileage is paid, when receipts are needed and how claims are submitted, checked and approved.",
        "keywords": ["expenses", "mileage claim", "claim form", "receipts", "parking on a delivery", "claim by the 20th", "reimbursement", "expense query", "inflated claim"],
        "questions": ["What expenses can I claim back?", "How do I claim mileage for using my own car?", "When is the deadline for submitting a claim?", "Do I need a receipt for a small amount?", "Who approves a claim over 200 pounds?"],
    },
    77: {
        "summary": "Sets out the monthly pay date and cut-off for changes, how payslips and P60s are issued, how pay errors and tax codes are handled and how bank details can be changed.",
        "keywords": ["pay", "payroll", "payslip", "wages", "cut-off", "late overtime", "tax code", "P60", "P45", "bank details change"],
        "questions": ["When do I get paid each month?", "My payslip has not arrived, who do I tell?", "Who do I speak to about a mistake in my pay?", "How do I change my bank details?", "Can the administrator change my tax code?"],
    },
    78: {
        "summary": "Lists the system accounts a new starter needs and how access is set up, plus what happens to accounts, devices and kit when someone leaves.",
        "keywords": ["new starter", "IT access", "accounts", "logins", "temporary password", "handheld app", "route app", "leaver", "lost device", "shared login"],
        "questions": ["What accounts does a new driver need before the first shift?", "How do I get a password for the order system?", "Can I share a login with a colleague?", "What happens to my accounts when I leave?", "Who do I tell if I lose my handheld?"],
    },
    79: {
        "summary": "Covers how office supplies are ordered and what is and is not stocked, plus the shared kitchen rules on mugs, fridge food, the dishwasher and the milk rota.",
        "keywords": ["stationery", "office supplies", "cupboard list", "printer paper", "label rolls", "order every second Monday", "kitchen", "fridge", "milk rota", "cleaning products"],
        "questions": ["How do I order more printer paper?", "Where do I write down supplies we have run out of?", "What happens to food left in the fridge?", "Who starts the dishwasher?", "Who buys the milk and coffee?"],
    },
    80: {
        "summary": "Sets out the five fields to capture on every customer enquiry, why channel and time are recorded, and how to log, promise and hand over an enquiry.",
        "keywords": ["enquiry", "intake", "call logging", "five fields", "consignment number", "web form", "counter enquiry", "log reference", "handover", "promise a response"],
        "questions": ["What do I need to capture when a customer rings?", "What if the customer does not know their consignment number?", "Can I promise a delivery time during intake?", "Do I still log an enquiry I sorted out on the call?", "How do I pass an enquiry to another team?"],
    },
    81: {
        "summary": "Explains what to ask before quoting a job, how to check the postcode, when to pass regular volume to the operations lead, and how quotes are sent, chased and logged.",
        "keywords": ["quote", "quotation", "new customer", "rate card", "surcharge", "dimensions and weight", "postcode check", "follow up", "valid for 14 days", "assumptions"],
        "questions": ["What details do I need before quoting a job?", "How long is a quote valid for?", "Should I quote regular volume work on the spot?", "How many times should I chase a quote?", "What surcharges go on a one-off quote?"],
    },
    82: {
        "summary": "Explains how account customers differ from ad hoc bookings in priority, invoicing, contacts and credit, and how requests outside a contract are handled.",
        "keywords": ["account customer", "ad hoc booking", "contract rate", "priority", "monthly invoice", "pay on delivery", "credit", "timed service", "favour outside contract", "booking"],
        "questions": ["Why does an account customer get priority over my booking?", "When does an ad hoc customer pay?", "Can an ad hoc customer get credit?", "Who do I pass an account query to?", "What do I say if an account customer asks for a Saturday run at weekday rates?"],
    },
    83: {
        "summary": "Gives the standard next-day service and the cut-off for each depot, same-day collection cut-offs, timed services, how lateness is measured and when late rates are escalated.",
        "keywords": ["cut-off", "service level", "next day", "same-day collection", "before noon", "before 10am", "timed service", "late delivery", "surcharge", "booking screen"],
        "questions": ["What is the cut-off for next-day delivery in Hull?", "Can I book a same-day collection in another city?", "Is a next-day parcel delivered at 6pm late?", "Which depots offer a before-10am service?", "What happens when a route goes above 5 per cent late?"],
    },
    84: {
        "summary": "Explains how bank holidays change working days, delivery, cut-offs and collections, how customers are warned, and how the Christmas period is planned.",
        "keywords": ["bank holiday", "public holiday", "depot closed", "cut-off", "trunk times", "working days", "Christmas planning", "peak", "premium job", "annual leave"],
        "questions": ["Do we deliver on a bank holiday?", "What are the cut-off times the day before a bank holiday?", "How do I explain a bank holiday delay to a customer?", "When is the Christmas plan put together?", "Can I take leave during the peak week?"],
    },
    85: {
        "summary": "Describes how the Christmas peak is staffed and managed, covering agency drivers, longer warehouse hours, daily parcel caps, space limits, returns and customer messages.",
        "keywords": ["Christmas peak", "December", "agency drivers", "parcel cap", "warehouse hours", "cages", "overspill area", "returns", "peak debrief", "recorded message"],
        "questions": ["When does the Christmas peak start and finish?", "How many parcels can a depot take in a day at peak?", "How is warehouse cover extended in December?", "What happens when a depot reaches 80 per cent of its cage space?", "When is the peak debrief held?"],
    },
    86: {
        "summary": "Covers picking the right van, checking the payload plate and door dimensions, use of the tail lift van, height limits at Hull and York, and what to do with a load that will not fit.",
        "keywords": ["van", "payload plate", "weight limit", "dimensions", "tail lift", "height restriction", "overloaded", "roof rack", "van allocation", "second run"],
        "questions": ["How much weight can a medium van carry?", "Will my van fit through the York gate?", "Who gets the tail lift van?", "What do I do if the load is over the payload?", "Where do I find tomorrow's van allocation?"],
    },
    87: {
        "summary": "Explains when a delivery needs two people, who can be the second person, how the job is done at the door, and what is recorded on the POD.",
        "keywords": ["two-person delivery", "heavy item", "50kg", "pallet", "stairs no lift", "second man", "manifest", "POD", "rebook", "insurance"],
        "questions": ["When does a delivery need two people?", "Can a customer help me lift a heavy item?", "What if the second person does not turn up?", "How long should a two-person delivery take?", "What goes on the POD for a two-person job?"],
    },
    88: {
        "summary": "Covers checking the postcode against the street name before dispatch, the common address problems, new-build and rural addresses, and how address changes are handled.",
        "keywords": ["wrong address", "postcode check", "address query", "new build", "flat number missing", "house name", "rural address", "shipper", "address change", "consignment notes"],
        "questions": ["What do I do if the postcode does not match the street?", "Who do I ring about a missing flat number?", "What if the handheld cannot find a new-build address?", "Can a customer change the address after dispatch?", "What details does a rural address need?"],
    },
    89: {
        "summary": "Explains when to use What3words for rural and hard-to-find stops, how to take the three words, what the driver still has to do, and when to card instead.",
        "keywords": ["what3words", "three words", "rural delivery", "farm entrance", "postcode on a field", "no signal", "landmark", "private track", "carded", "delivery notes"],
        "questions": ["Should I use what3words instead of an address?", "Is it better to get the three words by text or over the phone?", "What do I do if the app is offline?", "How do I handle a farm track the van cannot use?", "Where do I record the three words?"],
    },
    90: {
        "summary": "Sets the access rules for delivering to schools, hospitals, care homes and nurseries, including where to go, who signs and what to do if access is refused.",
        "keywords": ["school delivery", "hospital", "care home", "nursery", "reception", "goods entrance", "signature", "safeguarding", "access refused", "POD"],
        "questions": ["Where do I deliver at a school?", "Can I take a parcel up to a hospital ward?", "Who signs for a delivery at a care home?", "What do I do if the site will not let me in?", "What should the POD say at these sites?"],
    },
    91: {
        "summary": "Advice on delivering to flats and apartments, covering missing flat numbers, intercoms and concierges, safe places in the lobby and what to do with no access.",
        "keywords": ["flats", "apartments", "intercom", "communal door", "concierge", "flat number", "high rise", "safe place", "lobby", "carded"],
        "questions": ["The flat number is missing from the label, what now?", "Can I leave a parcel in the lobby?", "Is a concierge allowed to sign for a parcel?", "What if the intercom is broken?", "What do I do if there is no access and no answer?"],
    },
    92: {
        "summary": "Explains when a parcel can be left with a neighbour and when it cannot, what the card and POD must show, and what happens if the customer says they did not agree.",
        "keywords": ["neighbour", "left with neighbour", "nominated neighbour", "signature", "card through the door", "house number", "high value", "age restricted", "flats", "complaint"],
        "questions": ["Can I leave this parcel with next door?", "What must the card through the door say?", "Can a neighbour refuse to take a parcel?", "What if the customer says they never agreed?", "Which parcels must never go to a neighbour?"],
    },
    93: {
        "summary": "Explains how to record and handle a refused delivery, including asking the reason, photographing damage, getting a signature, returning the parcel and notifying the shipper.",
        "keywords": ["refused", "refusal", "rejected parcel", "damaged packaging", "wrong item", "return to sender", "quarantine", "shipper notified", "refusal note", "redelivery"],
        "questions": ["What is the difference between a refusal and a failed delivery?", "What do I do if the customer refuses because of damage?", "Does the parcel go straight back to the sender?", "How long is a refused parcel held at the depot?", "Can a refused parcel be redelivered if the customer changes their mind?"],
    },
    94: {
        "summary": "Sets out when a delivery photo must be taken, what the photo should show, what must never be photographed or shared, and how long photos are kept.",
        "keywords": ["photo", "POD photo", "safe place photo", "evidence", "damaged parcel", "van defect", "privacy", "90 days", "customer objects", "group chat"],
        "questions": ["When do I need to take a photo?", "What should be in the photo of a safe place delivery?", "Can I photograph the customer or their hallway?", "Can I put delivery photos in the group chat?", "How long are photos kept?"],
    },
    95: {
        "summary": "Explains how to report that you cannot come to work, how the dispatcher arranges cover, how a no-show is followed up, and the rules for returning after sickness.",
        "keywords": ["absence", "sick", "ring in", "no-show", "cover", "rota", "self-certification", "doctor's note", "return to work", "holiday"],
        "questions": ["By what time do I need to ring in if I am sick?", "Is a text enough to report absence?", "What happens if I do not turn up and do not ring?", "Do I need a doctor's note after sickness?", "Can I ring in sick for a day of leave that was refused?"],
    },
    96: {
        "summary": "Explains how the depot communicates through the noticeboard, the morning briefing and the radio briefing, what the group chat is for, and how suggestions and bad news are handled.",
        "keywords": ["noticeboard", "briefing", "6:15am", "group chat", "announcements", "rota change", "safety notice", "suggestions box", "radio", "team communication"],
        "questions": ["Where do I find official rota changes?", "What time is the morning briefing and how long does it last?", "Can I put a customer's address in the group chat?", "Where do I put a suggestion?", "How do I get the briefing if I am already out on the road?"],
    },
    97: {
        "summary": "Covers how feedback, reviews and surveys are logged and handled, including compliments about drivers, complaints and public reviews, the quarterly survey and monthly themes.",
        "keywords": ["feedback", "complaint", "compliment", "review", "survey", "escalation", "review site", "themes", "voucher", "third-party carrier"],
        "questions": ["How do I log a compliment about a driver?", "Should I reply to a bad review online?", "Who gets the quarterly survey?", "Can we offer a voucher in exchange for a review?", "What happens to the top feedback theme each month?"],
    },
    98: {
        "summary": "Practical advice for drivers on heat, cold and long days, plus what to do about mental load, where the quiet room is and how to raise concern about a colleague.",
        "keywords": ["wellbeing", "hot weather", "cold weather", "water", "sun cream", "long day", "breaks", "mental health", "quiet room", "spare gloves"],
        "questions": ["What should I do if the van cab is too hot?", "What do I do if my route is running two hours beyond the plan?", "Where can I get spare gloves in winter?", "Is there somewhere quiet I can sit for ten minutes?", "Who do I talk to if a difficult customer is still on my mind?"],
    },
    99: {
        "summary": "Explains how agency drivers are checked and inducted, what brief they are given and how their work is limited at first, plus the rules for hired vehicles and checking agency hours.",
        "keywords": ["agency driver", "hired driver", "licence check", "right to work", "insurance", "induction", "shadow day", "hired van", "letter of authority", "agency invoice"],
        "questions": ["What checks are done before an agency driver starts?", "What happens on an agency driver's first day?", "What does the one-page brief cover?", "What do we check on a hired van?", "What if the agency hours do not match the invoice?"],
    },
    100: {
        "summary": "Explains which depot faults must be reported immediately and which within the week, how the fault log works, how contractors are handled and which maintenance checks happen.",
        "keywords": ["fault", "maintenance", "repair", "fault log", "health and safety", "roller shutter", "leak", "trip hazard", "contractor", "tail lift service"],
        "questions": ["Which faults need reporting straight away?", "Where is the fault log kept?", "Can I fix a flickering light myself?", "Who books a contractor?", "How often is the roller shutter serviced?"],
    },
}
