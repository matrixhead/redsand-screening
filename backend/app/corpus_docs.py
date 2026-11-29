"""The office's reference documents, seeded into `internal_corpus`.

Each one is a note or guide a dispatcher might need when answering a driver
or a customer. Ids are fixed so the enrichment and the vectors can refer to
them without a lookup.
"""

DOCS: tuple[tuple[int, str, str], ...] = (
    (
        1,
        "Failed delivery: carding and reattempt",
        """A delivery is only counted as attempted when the driver has physically been at the address, waited at least two minutes, rung the bell or knocked, and tried the contact number on the manifest. If nobody answers and there is no safe place agreement, the driver cards the parcel.

Carding means leaving the printed calling card with the date, the driver's route code, the depot phone number and the reattempt date already filled in. Do not write the customer's full name on the card if the address is a shared building; the house number and surname initial is enough. Take a photo of the card in situ, then scan the parcel as "attempted" on the handheld before returning to the van. Never card a parcel and leave it on the step; that is a doorstep abandonment and counts as a lost parcel if the customer disputes it.

The default reattempt is the next working day on the same route. Dispatchers should not move a reattempt to a different route unless the customer asks, because route familiarity is what gets parcels delivered. Leeds and York reattempts run on R-01, R-02 and R-05 respectively; Hull alternates between R-03 and R-04 depending on which side of the river the address sits.

If the second attempt also fails, the parcel goes to the depot and the customer is contacted by phone. Third attempts are chargeable and must be agreed before booking. After 7 days unclaimed, start the return-to-sender process. Record every attempt in the notes field with time, driver and outcome, because complaints are almost always decided on the strength of those notes.""",
    ),
    (
        2,
        "Safe place: what we will and will not accept",
        """A safe place is somewhere the customer has nominated in writing, either at the point of order or in a later message we have kept. Verbal nominations are accepted only if the dispatcher records them in the order notes with a timestamp and the name of the person who gave them.

Acceptable safe places include a porch, a covered side passage, a named neighbour at a stated address, a workplace reception, a parcel locker and a locked communal lobby where the customer has confirmed they can retrieve it. Not acceptable: doorsteps, doorways visible from the pavement, bin stores, under cars, inside wheelie bins, on top of gas boxes, or anywhere the parcel would be visible to passers-by.

Drivers must not invent a safe place. If the customer says "just leave it anywhere", the answer is that we need a specific spot, and if they cannot give one the parcel is carded. This protects the driver as much as the customer.

Where a safe place is used, the scan must be marked "left safe" and the photo must show the parcel in position and the surrounding door or wall so the location is identifiable. Do not photograph a neighbour's front door number if the customer asked for discretion.

High-value parcels, age-verified items and anything over roughly 200 pounds in declared value are never left in a safe place, even with permission. They need a signature or a face-to-face handover. If the customer insists, escalate to the operations lead rather than deciding on the spot.""",
    ),
    (
        3,
        "Proof of delivery and signature standards",
        """Every delivery needs a proof of delivery record: a scan, a timestamp, a geotag where the handheld has a fix, and either a signature or a named recipient. The POD is the only evidence that survives a dispute six weeks later, so treat it as the real product of the job.

Signatures must be legible enough to read a first initial and surname, and the printed name field must be filled in even when the customer scribbles. If the recipient is not the named customer, record the relationship, for example "neighbour at 14" or "reception, Leeds". Never sign on the customer's behalf, and never let a customer sign for a parcel that has not been handed over yet.

Photos are supporting evidence, not a replacement for a signature. Take one photo showing the parcel and the door or building, and a second if the parcel is left in a porch or with a neighbour. Keep faces out of frame where possible; if a customer's face is unavoidable, do not upload it.

PODs sync to the depot server whenever the van is in signal range. If a scan fails to sync, the driver must tell the dispatcher at the end of the shift and the dispatcher marks the job as POD pending in the notes. Do not re-scan a job to force a sync, as that creates duplicate records that finance then has to unpick.

Dispatchers spot-check five PODs per driver per week. Recurring problems, such as missing printed names or photos that do not show the address, go into the monthly one-to-one rather than being raised in the group chat.""",
    ),
    (
        4,
        "Damaged parcel: intake, photos and quarantine",
        """Damage is recorded at the point it is found, not at the end of the shift. If a parcel is damaged on the van, the driver photographs it before moving it again, notes the time and location, and tells the dispatcher by radio or phone.

At the depot, damaged parcels go to the quarantine shelf in the returns area, never back into live stock. The warehouse operative logs the consignment number, the shipper, the customer, the type of damage and whether the contents are exposed. Four photos are taken: the outer box as received, a close-up of the damage, the label, and the contents if the box has been opened. Photos are uploaded against the consignment in the system before the parcel is moved again.

If the contents are intact and the outer packaging is only scuffed, the parcel can usually still be delivered, but the customer must be told at the door and asked to check the contents before signing. If the contents are damaged, do not deliver. Contact the customer the same day, apologise, and explain that a replacement or claim is being raised.

Glass, liquids and anything leaking are handled with gloves and moved to the spill tray. A leaking parcel is never stored above other freight. If a leak has contaminated other parcels, isolate those too and photograph the whole shelf.

The operations lead reviews quarantine every Tuesday and decides: deliver, repack, return to sender, or write off. Write-offs need a photo and a one-line reason. Finance reconciles the write-off list against carrier claims at month end.""",
    ),
    (
        5,
        "Lost parcel: search and investigation steps",
        """A parcel is treated as lost when it has not been scanned for 48 hours and cannot be found after a physical search. Before that, it is "missing in transit" and the tone with the customer should be calm and factual.

The search order is: the van it was last loaded onto, the depot bay for its destination, the quarantine and returns shelves, the cage for the route, and finally the overspill area behind the loading bay. Two people search, and both sign the search sheet with the time. Most "lost" parcels are found within the first hour because they were scanned to the wrong cage.

If the search fails, the dispatcher opens an investigation with the consignment number, the last scan point, the driver, the route and a description of the packaging. The operations lead reviews it within one working day. Where a third-party carrier was involved, the investigation goes to their claims desk and we keep a copy of everything we sent.

The customer is contacted within 24 hours of the search starting, not left to chase. The standard line is that we are investigating, we have a named person on it, and we will update them by a specific date. Never promise a replacement before the shipper has agreed.

Drivers are asked for a short written account if the last scan was on their van. This is not disciplinary; it is evidence. The account is filed with the investigation and never shared with the customer in full.""",
    ),
    (
        6,
        "Redelivery booking and charges",
        """Redelivery is booked through the depot desk or by the dispatcher, never by the driver at the door. The customer picks a date at least one working day ahead so the parcel can be sequenced onto the right route.

Standard redelivery to the same address is free for the first reattempt. The second and subsequent reattempts carry a small charge, currently in the region of five to eight pounds, which must be quoted and agreed before the booking is made. Redelivery to a different address is treated as a new delivery and is always chargeable.

When booking, confirm the full address including postcode, the recipient name, a contact number, and whether a safe place or neighbour arrangement applies. Read the address back to the customer. Most redelivery failures are caused by a missing flat number or a business that closes at four.

Same-day redelivery is possible only in Leeds before 11am and only if the parcel is already at the Leeds depot. Do not offer it in Hull or York; the routes are already committed by then.

If the customer cannot take a weekday delivery, offer a Saturday slot where the route runs one, or depot collection. Depot collection is free and usually the fastest option. Record the booking in the system with the date, the route and the name of the person who took the call.

If a booked redelivery fails again, the customer is called before a third charge is applied.""",
    ),
    (
        7,
        "Cancellation before dispatch",
        """A cancellation is only effective once it is recorded in the system and the parcel is physically stopped. Telling the driver on the radio is not enough, because the van may already be loaded and the route sheet printed.

The dispatcher checks the scan history first. If the parcel has not been loaded, it is pulled from the cage, scanned as cancelled and returned to the outbound shelf for the shipper to collect or for us to return. If it has been loaded but the van has not left, the driver is called and the parcel comes off the van before departure. If the van has left, the parcel is delivered or carded as normal and the cancellation becomes a return.

The customer is told which of these applies in plain terms, without over-promising. "I have stopped it at the depot" and "it is already on the road, so the quickest route is to refuse it at the door" are both acceptable; "it is cancelled" when it is not is not.

Refusals at the door are logged as refused, not as cancelled, because the paperwork and the return charge differ. The driver notes the reason in the customer's words where possible.

Shippers who cancel repeatedly, more than roughly one in ten consignments, are flagged to the operations lead. It usually means their own order process is sending us jobs that have already been cancelled upstream.

Cancellations after 4pm for next-day collections are treated as next-day cancellations and may still incur the collection charge if the van has been routed.""",
    ),
    (
        8,
        "Complaint escalation ladder",
        """Every complaint is logged with a reference the same day, even if it is resolved on the phone. The log records the customer, the consignment, what happened, what the customer wants, and who owns it.

Level one is the customer service operative or dispatcher who takes the call. They aim to resolve within one working day: a redelivery, an apology, a small goodwill gesture within their authority. Level two is the operations lead, for anything involving money above about fifty pounds, a repeated failure, or a threat to go to the shipper or a review site. Level three is the director, for legal threats, injury, data breaches and anything likely to reach a trade body.

Escalation is triggered by the customer asking for it, by the same issue recurring three times, or by any mention of solicitors, the ombudsman, a chargeback or the local paper. Do not wait for the customer to shout; escalate on the facts.

The person who owns the complaint calls the customer back, not the other way round, and gives a time for the next update. Missed callbacks are worse than slow answers.

Write the resolution in the log in one or two sentences that a stranger could understand. "Refunded 6.50 redelivery fee, parcel delivered Tuesday" is useful; "sorted" is not.

Complaints about a driver are shared with the driver by the operations lead in private, with the customer's details removed. Complaints about a whole route go into the weekly operations review.""",
    ),
    (
        9,
        "Customer service script: delay enquiry",
        """When a customer rings about a late parcel, the first job is to find the consignment, not to explain. Ask for the consignment number, or the postcode and recipient surname. While the record loads, apologise once, briefly, and ask what they were expecting.

Once the record is open, read the last scan and the route. If the parcel is on the van and the route is running late, say so with a realistic window rather than a precise time. "It is on the van for today and we are running about two hours behind in your area" is better than a time we cannot keep.

If the parcel has not been scanned onto a van, say that plainly and explain what happens next: it will go out on the next available route, and we will confirm by text. Do not blame the warehouse, the driver or the weather by name.

If the customer is angry, let them finish, repeat the problem back in one sentence, and then offer one concrete action. Two options are better than none and better than five. For example: redeliver tomorrow, or collect from the depot this evening until 7pm.

Never say "I will get someone to call you" without a name and a time. Use "I am going to ask the Leeds dispatcher to call you before 5pm" and log it.

Close every call by confirming what happens next and when. If the customer is still unhappy, offer the complaints route and give the reference number before they ask for it.""",
    ),
    (
        10,
        "Delay messaging: SMS and email wording",
        """Delay messages go out when a route is more than 90 minutes behind its planned finish, or when a specific consignment will miss its promised day. They are sent by the dispatcher from the template list, not typed freehand, so the wording stays consistent and the tone stays calm.

The short SMS template reads: "SwiftRoute: your parcel is still out for delivery today but is running later than planned. We now expect it between [window]. Sorry for the wait. Reply HELP for the depot number." Keep the window to two hours and never give a single time.

The missed-day template reads: "SwiftRoute: we are sorry, your parcel will not arrive today. It is safe at our [city] depot and will be out on the next available route. We will text you with a new window. Reply HELP for the depot number."

For business customers, use email and name the account contact. For account customers with a service-level agreement, the operations lead sends the message, not the dispatcher.

Do not send delay messages after 8pm. If the delay is discovered late, send it first thing the next morning with an apology for the late notice. Do not send a delay message and then fail to deliver the next day; that is the single most common trigger for a complaint.

Every template message is logged against the consignment so the customer service team can see what the customer has already been told. If a customer replies, the reply goes to the depot inbox and someone must answer it within two hours during opening hours.""",
    ),
    (
        11,
        "ETA recalculation on the road",
        """The handheld recalculates the ETA after every scan, but it assumes the driver keeps moving at the current pace. On a route with school runs, parked cars and flats, that assumption is optimistic, so drivers should sanity-check the number before quoting it to a customer.

The rule of thumb is to add 10 minutes for every 10 stops remaining in a dense urban area, and 5 minutes per stop in a suburban area. Leeds city centre stops on R-01 and R-02 need closer to 12 minutes each between 3pm and 6pm. Hull stops east of the river need extra time if the bridge is up.

If the recalculated finish is more than an hour later than planned, the driver radios the dispatcher with the number of stops left and the reason. The dispatcher decides whether to send a message, move stops to another route, or ask the driver to skip non-urgent collections.

Never quote a customer a time you have not recalculated in the last 30 minutes. If a customer asks at the door about a later stop, give a window and say it is an estimate.

At the end of the route, the actual finish time is compared with the plan. Three consecutive days more than 45 minutes late on the same route is a scheduling problem, not a driver problem, and goes to the operations lead.""",
    ),
    (
        12,
        "Weather contingency: snow, ice and high wind",
        """Snow and ice are the most common reason we suspend routes in Yorkshire. The decision is made by the operations lead by 5am, after checking the forecast, the council gritting map and a call to the first driver out. Do not wait for the first van to slide.

If routes are suspended, the dispatcher texts affected customers by 7am using the missed-day template, with the reason given as severe weather and a commitment to rebook. All parcels stay at the depot, scanned as held, not as attempted.

If routes run but conditions are poor, drivers take the main gritted roads and skip any street that has not been treated. Rural stops around York and the East Riding are the first to be dropped. A skipped stop is a held parcel, and the customer is told the same day.

High wind affects tail lifts and anything carried on a roof rack. Above roughly 40mph gusts, tail lift deliveries are paused and two-person lifts are cancelled. Empty cages and tote lids must be weighted or stored inside.

Ice on the depot yard is cleared and salted before 6am by whoever opens up, with the salt bin checked weekly in winter. Report any untreated area to the operations lead immediately.

Drivers are never penalised for stopping when conditions are unsafe. Ring the dispatcher, explain, and the route is adjusted. The parcel is not worth an accident.""",
    ),
    (
        13,
        "Traffic contingency: closures and roadworks",
        """Before 6:30am the dispatcher checks the traffic feed for the M62, M1, A63 and the York ring road, and notes any closure that affects a route. Closures are written on the whiteboard and read out at the morning briefing.

If a closure affects a route mid-shift, the driver radios in with the location and the dispatcher reroutes using the map book. The handheld reroutes too, but the map book is faster when the signal is poor. Do not send a driver into a closure to "see if it clears".

For long-term roadworks, the route plan is adjusted for the duration rather than daily. The dispatcher updates the route sheet, tells the driver, and notes the change so the next person covering the route knows why the order looks odd.

When a closure adds more than 45 minutes to a route, the dispatcher decides whether to drop the lowest-priority stops. Priority order is: medical and care supplies, perishables, business customers with a stated cut-off, then everything else.

Customers affected by a closure get the delay message with the reason as "traffic" rather than a detailed explanation. Nobody needs to know which lane was shut.

If a driver is stuck and stationary for more than 20 minutes, they ring the depot rather than waiting silently, so the dispatcher can decide whether to pull stops or send help.""",
    ),
    (
        14,
        "Internet outage: paper fallback",
        """When the internet goes down, the work does not stop. The first person to notice checks the router lights, then rings the provider, then tells the operations lead. If the outage is likely to last more than 15 minutes, the depot switches to paper mode.

Paper mode means the route sheets printed at 6am become the record of truth. Drivers keep a paper manifest for every route, and each delivery is marked off with a time and a signature or a carded note. Scans are still taken on the handheld if it holds a local queue, but nobody waits for the screen to load.

At the depot, the counter uses the paper enquiry sheet for every call: name, number, consignment, issue, action promised. The sheet is photographed at the end of the shift so it is not lost.

When the connection returns, the dispatcher syncs the handhelds before doing anything else, then enters the paper records for anything that did not sync. Paper entries are marked "manual" with the initials of the person entering them.

No parcel leaves the depot in paper mode without a handwritten line on the manifest. No delivery is confirmed to a customer in paper mode unless the driver has confirmed it by radio or phone.

If the outage lasts into the next day, the operations lead decides whether to run a reduced route set. The fallback plan is kept in the blue folder by the dispatch desk and is reviewed every quarter.""",
    ),
    (
        15,
        "Phone and radio etiquette",
        """Answer the depot phone within three rings, with the depot name and your first name: "Leeds depot, this is Priya." Do not answer with "hello" or "yeah".

On the radio, use the route code first, then the message. "R-03 to base" gets attention; a long story does not. Keep transmissions under 20 seconds and repeat any number twice. If the message is sensitive, such as a customer's address or a complaint, switch to the phone.

Radio channels: channel 1 is the depot and all routes, channel 2 is warehouse and yard, channel 3 is the Leeds counter. Drivers stay on channel 1 unless told otherwise. Do not chat on channel 1 during the 7am dispatch window.

When calling a customer, say who you are, which company, and why you are calling, in the first sentence. Ask if it is a good time. If they are driving, offer to call back.

Never argue on the radio or in front of a customer. If a call is going badly, say "I will call you back" and ask the dispatcher or operations lead to take it.

Personal calls on the depot phone are limited to breaks and should be short. Mobile use while driving follows the law: hands-free only, and not at all while manoeuvring.

At the end of a call, confirm the action and the time, then hang up. The person who took the call owns the follow-up until it is handed over in writing.""",
    ),
    (
        16,
        "Timesheets and overtime",
        """Timesheets are submitted every Friday by 4pm for the week ending that day. Drivers record start time, break, finish time and any unpaid waiting over 20 minutes, with the reason. Warehouse staff record shift start and finish, and any overtime approved in advance.

Overtime must be approved by the operations lead before it is worked, except in an emergency such as a breakdown or an accident. Emergency overtime is noted on the timesheet with the reason and countersigned by the dispatcher.

Rounding is to the nearest 15 minutes. Do not round a 7:52 start to 8:00; record 7:52. Persistent rounding in the company's favour is treated as a timekeeping issue, and so is rounding in the employee's favour.

Breaks are 30 minutes unpaid for shifts over six hours, taken away from the wheel and not at the wheel with the engine running. A driver who cannot take a break because of the route must tell the dispatcher, who adjusts the plan or records the missed break.

Late timesheets delay payroll for everyone. The cut-off for the monthly pay run is the 20th; anything submitted after that is paid the following month unless the operations lead authorises otherwise.

Disputes about hours are raised with the operations lead within two weeks. Keep your own note of start and finish times; the van tracker is evidence but it is not the only evidence.

Overtime at weekends is offered by rota, not by seniority, and is confirmed in writing.""",
    ),
    (
        17,
        "Fuel cards: issue, use and lost cards",
        """Each van has a fuel card kept in the wallet in the driver's door pocket, not loose in the cab. Cards are issued per vehicle, not per driver, so the card stays with the van at shift change.

Fuel is bought at the nominated stations only, which are listed on the card sleeve. Using another station is allowed in an emergency but must be noted on the fuel log with the reason. The log lives in the glovebox and records date, mileage, litres, cost and the driver's initials.

The pump asks for the mileage and the card PIN. The PIN is not written on the card or stored in the cab. If a driver does not know the PIN, they ring the depot and the dispatcher reads it out, or authorises a card payment and a claim.

A lost or stolen card is reported to the dispatcher immediately so it can be cancelled. Do not keep using a card you have reported lost. The replacement goes to the depot, not to a home address.

Receipts are kept in the wallet and handed in with the timesheet. Missing receipts for more than two fills in a month are followed up by finance.

Mileage entered at the pump must match the odometer. If it does not, the discrepancy is noted on the log and reported the same day, because it usually means the wrong vehicle was selected.

Personal fuel is never bought on a company card. This is treated as a disciplinary matter, not an accounting error.""",
    ),
    (
        18,
        "Vehicle breakdown: roadside procedure",
        """If the van breaks down, the first priority is to get it somewhere safe. Move to the hard shoulder or a lay-by if the vehicle will move, put on the hazards, and get everyone out on the verge side, behind the barrier where there is one. Do not stand behind the van.

Call the depot before the recovery company, so the dispatcher knows where the parcels are and can start re-planning. Give the location, the van registration, the fault symptoms and whether the load is secure.

Then call the recovery number on the windscreen sticker. Give the same details. Do not attempt repairs at the roadside beyond changing a wheel if it is safe and you have been trained.

Parcels stay locked in the van until recovery arrives. If the van has to be recovered to a garage, the dispatcher arranges for the load to be transferred at the garage or for the van to come back to the depot first. Never leave parcels in an unattended vehicle overnight.

Record the time of the breakdown, the time recovery arrived, and the time the load was secured. The driver writes a short account the same day. Finance uses it for the recovery invoice and any insurance claim.

If the breakdown happens in a dangerous location, such as a live lane, call 999 before anyone else. The parcels can wait.

Drivers are not expected to make up lost time after a breakdown. The dispatcher adjusts the route.""",
    ),
    (
        19,
        "Accident reporting and post-incident steps",
        """Any accident involving a company vehicle, however minor, is reported to the depot immediately, even if there is no damage and no injury. The dispatcher logs the time and location and informs the operations lead.

At the scene: stop, switch off the engine, put on hazards, and check for injuries. Call 999 if anyone is hurt or the road is blocked. Do not move an injured person unless there is immediate danger. Exchange names, addresses, phone numbers, insurance details and vehicle registrations with the other party, and photograph the position of the vehicles, the damage and the road layout.

Do not admit fault, do not offer to pay for damage, and do not discuss who was to blame, even informally. Give the facts to the operations lead and let the insurers handle it.

Complete the accident report form the same day, with a sketch of the junction or road, the weather, the light and the speed. If a witness is willing, take their name and number.

The vehicle is not driven again until the operations lead confirms it is roadworthy. If it is not, it is recovered.

Any injury is recorded in the accident book within 24 hours, and an over-three-day injury is reportable to the enforcing authority. The operations lead handles that, not the driver.

The driver is offered a debrief within 48 hours. The purpose is learning, not blame, unless the investigation shows a serious breach.

Insurance notification is handled by the operations lead within 24 hours, with the report form, the photos and any witness details. Do not contact the insurer directly, and do not agree a repair or a payment with the other party. If the other party asks for our insurance details, give them the company name and the policy number from the card in the glovebox, and nothing else.

The vehicle is photographed from four corners and close up on the damage, in daylight if possible. The photos are uploaded to the incident folder the same day, because phones get wiped and memory cards fail. The dashcam, where fitted, is removed and its footage downloaded before the vehicle goes to the garage. Footage is kept for the insurer and is not shared with anyone else without the operations lead's agreement.

Near misses are reported too, using the same form but marked as a near miss. A near miss that is not reported is a crash waiting to happen on the same corner next month, and the operations lead reviews them monthly for patterns.""",
    ),
    (
        20,
        "Manual handling and loading safely",
        """Most injuries at SwiftRoute happen in the back of a van, not on the road. The rule is simple: if it feels too heavy or too awkward, get help or use a trolley. Nobody is expected to prove anything by lifting alone.

A single parcel over 25kg needs two people or a sack trolley. Anything over 50kg, or any item longer than two metres, is a two-person lift and the dispatcher must know before it is loaded. If the label says "team lift" and you are alone, ring the depot.

Lift with the legs, keep the load close, and do not twist while carrying. Move your feet instead. When loading, put heavy items at the bottom and against the bulkhead, and never stack above shoulder height in a way that blocks the rear doors.

Keep the load floor clear of loose straps and packaging. A parcel that slides during braking is a hazard to the driver and a damage claim waiting to happen.

Wear gloves when handling anything with a rough or wet surface. Safety shoes are mandatory in the warehouse and yard, and strongly recommended on the round.

If you feel a strain, stop, report it to the operations lead, and record it in the accident book the same day. A niggle reported early is a day off; a niggle worked through is often three weeks off.

The warehouse keeps trolleys by each bay. If a trolley is missing, tell the warehouse operative rather than carrying by hand.""",
    ),
    (
        21,
        "Uniform, PPE and appearance",
        """Uniform is issued on the first day and replaced when it wears out, not when it goes out of fashion. The standard issue is two polo shirts, one fleece, one waterproof jacket, work trousers and safety shoes. Drivers also get a hi-vis vest, which must be worn whenever you are outside the van near traffic.

Uniform is worn on shift, clean and presentable. If a customer sees a scruffy driver, they assume a scruffy parcel handling operation, and they are usually right. Trousers must not be ripped or held up with tape. If your kit is damaged, ask the administrator for a replacement and hand back the old item.

Safety shoes are mandatory in the warehouse, the yard and the loading bay. Trainers are not acceptable, even on a hot day, because a dropped parcel does not care about the weather. Drivers may wear their own sturdy boots if they are black and in good condition.

PPE for specific jobs: gloves for damaged or leaking parcels, a high-vis vest for yard work and tail lifts, and a torch for unlit communal areas. The warehouse keeps a box of spare gloves and vests by the door.

No football shirts, no political slogans, no offensive graphics. Visible tattoos are fine; offensive tattoos are not. Hair that reaches the shoulders is tied back when working near machinery.

Jewellery is limited to a plain ring and a watch on the round. Loose chains and dangling earrings catch on cages and tail lifts.

If you are asked to attend a customer site, the full uniform with the branded jacket is expected. A hoodie over the polo is not a uniform.""",
    ),
    (
        22,
        "Holiday booking and route cover",
        """Holiday is booked through the administrator, not by telling your driver mate. Requests go in at least four weeks ahead for anything longer than two days, and six weeks ahead for the Christmas period.

The leave year runs from January to December. Everyone gets the statutory minimum plus the bank holidays that fall outside the rota, and the exact entitlement is on your contract. Carry-over is limited to five days and must be used by the end of March.

Only two drivers per depot can be on leave at once, and never two drivers from the same route pair. Leeds R-01 and R-02 cannot both be off in the same week. Hull R-03 and R-04 can overlap for one day only, with the operations lead's approval.

When a driver is on leave, their route is covered by the other driver at that depot first, then by an approved agency driver, then by a reduced route. Agency drivers are booked at least a week ahead and are briefed on the route the day before.

The dispatcher updates the rota board in the office and the shared calendar on the same day a request is approved. If the two disagree, the rota board wins until the administrator fixes it.

Sickness is not holiday. Ring the depot before 6am on the first day of sickness, and every day after that unless the operations lead agrees otherwise. A doctor's note is needed after seven days.

Holiday requests made during a peak week are declined with a reason and an alternative date.""",
    ),
    (
        23,
        "Onboarding: the first week",
        """Day one starts at 8am at the depot, not on the road. The new starter is met by the operations lead or the administrator, given a locker, a uniform and a copy of the driver handbook, and walked round the building.

The first morning covers: fire exits and assembly point, first aid kit and first aider, the accident book, where the toilets and kitchen are, how to clock in, and who to ask for what. Then a short session on the company, the three depots and how a parcel gets from a shipper to a door.

Day one afternoon is paperwork: right to work, bank details, emergency contact, driving licence check and a declaration of any points. The licence is checked again every six months.

Day two is warehouse and depot: receiving, put-away, cage labels, the returns shelf and the quarantine area. The new starter shadows a warehouse operative for the morning and does a supervised put-away in the afternoon.

Day three is a route shadow with an experienced driver, ideally the one they will cover for. No driving unless the operations lead has seen the licence and the driver has been added to the insurance.

Day four is systems: handheld, scanning, POD photos, the depot inbox and the paper fallback. Day five is a review with the operations lead, a quiz on the handbook and the signing of the training record.

Nobody drives alone in week one. Nobody is left on the counter alone in week one either.""",
    ),
    (
        24,
        "Driver sign-off and route familiarisation",
        """Before a driver covers a route alone, they must be signed off on that route by the operations lead or by the regular driver acting as a buddy. Sign-off is route-specific: knowing Leeds does not mean you know Hull.

The sign-off has three parts. First, a drive of the full route with the regular driver, including the awkward stops: the market loading bay, the school with the 8:30 restriction, the flats with the broken intercom. Second, a written check on the delivery rules: safe place, carding, refusals, PODs and cash on delivery. Third, a solo day with the regular driver available by phone and the dispatcher watching the scans.

The buddy signs the route card and notes any stops that need a warning. Those notes are copied to the depot folder so the next cover driver sees them.

A driver who has not covered a route for more than eight weeks does a half-day refresher before a full solo day. Routes change: a new one-way system or a closed loading bay can turn a familiar route into a frustrating one.

Agency drivers get a shortened version: a two-hour shadow, the route card, the depot phone number and a named contact. They do not get the keys to the building.

If a driver repeatedly misses the same stop or takes the wrong entrance, the operations lead reviews the route card rather than assuming carelessness. Often the card is out of date.""",
    ),
    (
        25,
        "Keys, fobs and building access",
        """The depot key set is held by the opener and the operations lead. Spare sets live in the key safe by the office door, and the code is known to the operations lead, the administrator and the opener. The code is not written on the safe or in the shared calendar.

Drivers carry the van key and the fuel card only. They do not carry depot keys unless they are opening or closing. A driver who needs the toilet at 6am should be let in by the opener, not given a key.

Keys are signed out on the key board. Each hook is labelled: front door, yard gate, roller shutter, key safe, Leeds counter, Hull bay, York store. If a key is missing, the board shows who had it last.

Lost keys are reported the same day. A lost depot key means the lock is changed, not just a new key cut, because we cannot know who has the old one. The cost sits with the depot budget and the incident is reviewed by the operations lead.

Fobs are not shared or lent. A fob that stops working is reported to the administrator, not fixed with tape or a coin.

The alarm code is given to openers and closers only and is changed when someone leaves. Do not give the code to a driver who is covering a late shift unless the operations lead has approved it in writing.

At the end of the day, the last person out checks the roller shutter, the yard gate, the office door and the alarm, in that order.""",
    ),
    (
        26,
        "Depot security and alarm response",
        """The alarm is set whenever the building is empty, including short gaps of ten minutes. An unset alarm is the most common finding in the monthly security check.

Opening procedure: arrive in pairs where possible, check the exterior for damage or forced doors, unlock the front door, disarm the alarm within 30 seconds, and walk the building before switching on the lights in the warehouse. If anything looks wrong, do not enter. Ring the operations lead and, if there is evidence of a break-in, the police.

Closing procedure: walk the building, check the toilets, the canteen and the loading bay, lock the roller shutter and the yard gate, set the alarm, and wait for the confirmation tone before leaving the car park.

The alarm monitoring company rings the operations lead first, then the opener. If neither answers within ten minutes, they call the keyholder list. The list is kept up to date by the administrator and reviewed quarterly.

CCTV covers the yard, the loading bay and the counter. Footage is kept for 30 days and only the operations lead can export it. Requests from the police go through the operations lead, with a reference number.

Visitors sign in at the office and wear a visitor badge. Contractors are escorted in the warehouse. Nobody props the roller shutter open with a pallet, even for a delivery; it defeats the alarm zone and lets the weather in.

If you see someone you do not recognise in the yard, ask who they are and who they are meeting. Politely, but ask.""",
    ),
    (
        27,
        "Leeds depot: opening hours and daily rhythm",
        """The Leeds depot on the industrial estate off the ring road opens at 5:30am and closes at 7pm on weekdays. Saturday is 6am to 2pm. It is closed on Sundays and bank holidays except for pre-booked collections.

The opener arrives at 5:15am, disarms, checks the yard, puts the kettle on and prints the route sheets by 5:45am. The first vans leave at 6:15am for the city centre routes, because the loading restrictions bite at 7am and the early start is worth more than any routing software.

The counter opens at 8am. Collections are accepted until 6:30pm. Anything brought in after that is booked for the next day, unless the customer has rung ahead and the warehouse operative has agreed to wait.

The warehouse team starts at 6am and finishes at 3pm, with a late shift until 7pm for inbound trunks. The trunk from Hull arrives around 1pm and the trunk from York around 3pm. Both are unloaded within 45 minutes.

The dispatch desk is staffed from 6am to 6pm. After 6pm the phone diverts to the operations lead's mobile. Do not give that number to customers.

The last person out does the closing check. If the late trunk is running more than an hour behind, the operations lead decides whether to hold the building open or divert the trunk to the morning.

Parking in the yard is tight. Vans reverse into the bays, cars park along the fence and never block the roller shutter.""",
    ),
    (
        28,
        "Hull depot: loading bay and yard access",
        """The Hull depot is the tightest of the three. The yard is entered from the side street, not the main road, and the gate opens outward, so a van waiting on the main road blocks the bus lane and attracts attention from the council.

Approach from the west and indicate early. The gate code is on the key board, not on the gate. The roller shutter is 3.2 metres high and 2.8 metres wide; anything wider goes through the yard and in via the goods door, which needs two people to open.

The loading bay holds two vans at a time. Vans reverse in, nose out, and the engine is switched off before the shutter goes up. Do not leave a van on the bay while you go for a break; the bay is the bottleneck for the whole depot.

There is no customer parking. Collections are by appointment and the customer waits at the pedestrian door on the corner, not in the yard. The counter is a hatch, not a waiting room, and there is no shelter, so tell customers to wait in the car if it is raining.

The neighbour, a tyre fitting business, uses the shared access and has right of way. Never block their doors, even for five minutes. Complaints from them go straight to the landlord.

Refuse collection is Tuesday morning. The bins are moved to the gate on Monday night and back by 10am on Tuesday. Do not park in the bin space on Monday night.

In heavy rain the yard drains slowly and the bay floods at the low corner. Move parcels onto pallets and tell the operations lead if the water reaches the door line.""",
    ),
    (
        29,
        "York depot: city centre restrictions and access",
        """York is the depot where the last hundred metres cause the most trouble. The depot itself sits outside the bar walls, but most of the deliveries are inside them, and the city treats vans differently from cars.

The city centre has pedestrianised streets with loading windows, usually before 10:30am and after 4:30pm. Outside those windows, a van on those streets is a penalty waiting to happen, even with hazards on. Drivers should plan the pedestrian zone stops for the first hour of the route.

The bar walls have height and width limits at the gates. The van fits through Micklegate Bar and Bootham Bar but not with a roof rack loaded high. If in doubt, use the ring road and approach on foot with a trolley.

Residents' parking zones cover much of the inner city. A delivery to a permit zone is a two-minute stop at most, with the driver staying with the van. Do not park in a loading bay unless you are actively loading; the traffic wardens in York are quick and unsympathetic.

The depot yard is small and shared with a print shop. Vans park nose-in along the wall, and the print shop's van has the space nearest the door. Do not block it, even briefly.

The counter opens at 9am and closes at 5pm, earlier than Leeds and Hull, because the shop next door closes at 5:30 and the shared alarm covers both units. Late collections go to Leeds.

York routes use the park and ride car parks as a staging point for the city centre in December, when the roads are busiest.""",
    ),
    (
        30,
        "Leeds: parking, loading and problem areas",
        """Leeds city centre rewards a driver who knows the loading bays and punishes one who guesses. The main bays are on Vicar Lane, Call Lane, Greek Street and the back of the markets. Most are 20-minute bays, enforced, with cameras rather than wardens.

The Victoria Gate service yard is accessible from the rear and takes vans up to 3.5 tonnes. The security desk wants the consignment number and the company name. Do not use the customer car park for deliveries.

The university area is difficult between 8:30am and 9:30am and again at 4pm. Student accommodation blocks often have a reception that will take parcels, which is faster than trying each flat. Ask reception first.

Headingley and Hyde Park have narrow terraced streets with permit parking on both sides. Park on the main road and walk, or you will be blocked in by a bin lorry. The 11am school run near the primary school is best avoided.

Armley and Kirkstall are straightforward except for the retail park, where the service road is one-way and the barrier needs a code that the customer must give.

The ring road is the default route between the north and east of the city. Cutting through the centre to save a mile costs twenty minutes.

In the Christmas market period, around late November to Christmas Eve, Millennium Square and the surrounding streets are closed. The dispatcher issues a temporary route card. Follow it; the handheld does not know about the market.""",
    ),
    (
        31,
        "Hull: areas, parking and river crossings",
        """Hull splits cleanly into the west side, the old town and the east side, and the river is the thing that decides your day. The two crossings are the A63 bridge and the tidal barrier route; when the bridge lifts, traffic backs up for 15 to 25 minutes.

West side deliveries, including Anlaby, Hessle and Willerby, are easy: wide roads, driveways, mostly residential. Parking on double yellows is enforced but the side streets are usually fine for a short stop.

The old town has cobbles, narrow lanes and one-way systems that make no sense until you have driven them. The Fruit Market area has loading bays but they are used by the market traders from 5am. Deliveries after 10am are easier. Do not drive into the pedestrianised zone around the marina.

East side, including Garden Village and Sutton, is straightforward but further than it looks. Allow 20 minutes between the last west stop and the first east stop. The east side has more flats and fewer driveways, so expect more carding and more neighbour deliveries.

The retail parks on the A63 have service roads behind them. Use the service road, not the customer car park, and never leave a van in a disabled bay, even for two minutes.

Hull Royal Infirmary deliveries go to the main reception, not the ward, unless the consignment is marked for a department. Security will direct you.

In snow, the east side and the Holderness Road corridor are usually cleared first. The old town is last, and the cobbles are treacherous.""",
    ),
    (
        32,
        "York: areas and delivery notes",
        """York is small enough to learn in a fortnight and fiddly enough to keep learning for a year. The river splits the city into the west side, the centre and the east, and the bridges are the pinch points.

The centre inside the walls is mostly pedestrian and mostly delivery by trolley. Clifton, Heworth and Fulford are conventional suburbs with driveways. Acomb and Holgate are dense terraces with permit parking and no off-street space, so expect to walk.

The railway station area is restricted. Deliveries to the station go to the parcel office on the side, not the main concourse, and the staff there are helpful if you are polite and quick.

The university has two campuses. The west campus takes deliveries at the main goods entrance off the ring road; the city centre campus has a loading bay on the side street that is free before 9am.

St Nicholas Avenue and the streets off it flood in wet winters. The dispatcher checks the flood alerts and reroutes to the higher approach. Do not drive through standing water to reach a stop; card it and explain.

The racecourse and the retail parks on the ring road are easy, with proper service yards. The hospital is busy all day and the drop-off is a 10-minute bay with a warden.

Tourist season, roughly Easter to October, doubles the traffic in the centre. Allow an extra 15 minutes for any centre stop and use the back streets rather than the inner ring road.

The Christmas market closes Parliament Street and St Sampson's Square from mid-November.""",
    ),
    (
        33,
        "Pricing, surcharges and quoting",
        """Standard pricing is per consignment by size band and destination, with a per-kilo rate above the band limit. The current rate card is on the office wall and in the shared folder. Do not quote from memory, and do not quote a price you have not checked that day.

Surcharges apply for: Saturday delivery, timed before 10am, tail lift, two-person delivery, redelivery after the first attempt, address change after dispatch, and anything over 25kg per item. Congestion and clean air zone charges are passed through at cost for Leeds and York centre drops where they apply to us.

Quotes to new customers are valid for 14 days and must be confirmed in writing, with the assumptions listed: number of parcels, size, collection window, delivery window and whether the price includes VAT. Verbal quotes are followed up by email the same day.

Account customers get a monthly rate rather than per-job pricing. The operations lead sets account rates; dispatchers do not negotiate them.

Discounts above 10 per cent need the operations lead. Anything that looks like a loss-leader, such as a same-day run to Hull for a single envelope, is priced at cost plus a margin or declined politely.

Never quote a price for a third-party carrier job without checking their current rate; ours is a handling fee on top.

If a customer says a competitor is cheaper, ask what is included. It is usually a drop-off price, not a collected delivery, and the comparison is not like for like.

All pricing queries that you cannot answer go to the operations lead, not to finance.""",
    ),
    (
        34,
        "Cash on delivery: collection and reconciliation",
        """Cash on delivery is accepted on a limited number of routes and only for customers who have been approved by the operations lead. The driver collects the exact amount shown on the manifest, in cash, before handing over the parcel.

Count the cash in front of the customer, state the amount, and give a receipt from the book. Do not accept a cheque, a card, an IOU or "I will pay the driver next time". If the customer cannot pay, the parcel goes back to the depot and the job is logged as a failed COD, not as a refusal.

Cash is carried in the locked tin in the cab, not in a pocket or a bag. The tin is handed to the dispatcher at the end of the shift and counted in front of the driver. Both sign the COD sheet.

The float is checked at the start of the shift: receipt book, tin, and the manifest total. If the manifest total and the cash do not match, the dispatcher records the difference and the driver writes a note before leaving the depot.

Never leave the tin in the van overnight and never take it home. If a driver is on a late route and the depot is closed, the tin goes in the safe and the operations lead is told.

Card payments at the door are not available. If a customer asks, explain that COD is cash only and offer depot payment or a redelivery.

Reconciliation happens daily. Missing cash is investigated the same week, and repeated shortages are a disciplinary matter.""",
    ),
    (
        35,
        "Perishables: chilled, frozen and short-life goods",
        """Perishables are identified by a label and by the consignment type in the system. Chilled goods must stay between 2 and 8 degrees, frozen below minus 18. The van has a chiller compartment, and it is switched on before loading, not after.

Load chilled and frozen last, so they are first out. Keep the compartment door closed between stops. Do not put chilled goods next to the heater or in direct sun, and do not use the chiller for anything that is not food.

A temperature logger travels with every chilled consignment. The driver checks it at the first stop and at the end of the route. If a reading is outside range, the parcel is quarantined and the customer is told before delivery.

Delivery windows for perishables are tighter: before noon where the customer has asked, and always within the day. If the route is running late, the dispatcher calls the customer and offers a morning delivery the next day rather than leaving food on a doorstep.

Frozen goods are never left in a safe place. They need a handover or a freezer at the destination. If nobody is in, the parcel comes back and the customer is called.

Short-life items, such as bakery and flowers, are delivered first on the route and never held overnight at the depot. If they cannot be delivered, they are returned to the shipper the same day.

The chiller is cleaned and defrosted every Friday. The cleaning is logged on the sheet by the warehouse door.

A temperature excursion is anything outside 2 to 8 degrees for chilled, or above minus 18 for frozen. If the logger shows an excursion, the driver stops, photographs the logger reading, and rings the dispatcher before delivering. The parcel goes to quarantine on return and the shipper decides whether it can be sold. Do not deliver food that has been warm and do not put it back in the chiller as if nothing happened.

Chilled parcels are never left in a safe place, even with permission, because a porch in July is not a fridge. If the customer is out, the parcel comes back and is redelivered the next morning or collected from the depot.

The chiller is checked and signed for at the start of every shift, and the reading is written on the sheet. A chiller that is above 8 degrees at loading is not used until it has run for 30 minutes and come down.""",
    ),
    (
        36,
        "Fragile items: packing, handling and claims",
        """Fragile items need to survive three journeys: the shipper's van to us, our van to the customer, and the customer's hands. Our packing standard assumes the parcel will be dropped from waist height onto a concrete floor.

Glass and ceramics are wrapped individually, then boxed with at least 5cm of cushioning on every side. Boxes are marked FRAGILE on two faces, but the marking is a hint, not a guarantee. Do not rely on it.

On the van, fragile parcels go in the rack above the load floor, wedged so they cannot slide, and never under anything heavier. If there is no rack space, they go last in and first out, on the passenger seat footwell if they are small enough.

At the door, hand the parcel over rather than leaving it. Ask the customer to check it before signing if the box is marked fragile or the contents sound loose. If the customer is not in, fragile items are not left in a safe place unless the customer has specifically agreed in writing.

A rattle, a crushed corner or a wet patch is a reason to stop and photograph. Do not open a customer's parcel to check unless the customer is present and asks you to.

Claims for fragile goods are stronger with photos of the packaging, not just the item. Keep the box and the packing material until the claim is settled; the customer service team will ask for them.

Repeated breakage on one route is usually a loading problem. The dispatcher reviews the load order with the driver.""",
    ),
    (
        37,
        "High-value items: two-person rule",
        """High-value consignments are flagged in the system and carry a red label. The threshold is roughly 500 pounds declared value, or anything containing jewellery, watches, phones, laptops or documents such as passports and tickets.

High-value items are never left in a safe place, never left with a neighbour, and never left in the van overnight. They are loaded last, stored in the lockable cage behind the cab, and handed over face to face.

Two people are required for delivery where the item is over 1,000 pounds or bulky, or where the address is a shared building with no secure reception. The second person can be another driver, a warehouse operative or the dispatcher, but must be named on the manifest.

Check the recipient's name against the manifest. If someone else answers, ask for the named recipient or for authority. A partner or flatmate can sign if they confirm the recipient's name and live there; a random person in a lobby cannot.

The signature, printed name, photo of the item in hand and the time are all recorded. Do not photograph the item's serial number in a way that is visible to passers-by.

If the customer is not in, the item returns to the depot and is booked for redelivery or collection. It is not carded and left.

Any loss or damage is reported to the operations lead within one hour, not at the end of the day, because the insurer's clock starts at the incident.

The cage key is held by the dispatcher and the operations lead only.""",
    ),
    (
        38,
        "Third-party carriers: handover and tracking",
        """Some consignments travel with a partner carrier when they are outside our three cities or when our vans are full. The handover is the weak point, so it is documented every time.

Outbound handover: the parcel is scanned to the carrier, weighed, and photographed on the handover bay with the carrier's label visible. The carrier signs the handover sheet with a name, a time and a vehicle registration. No signature, no handover.

The carrier's tracking number is entered against our consignment before the parcel leaves the building. If the carrier's system is down, the number is written on the sheet and entered when it comes back.

Inbound from a carrier: check the count against the manifest before signing. Sign for the number received, not "goods received in good order" if the count is short. Note any damage on the carrier's sheet in their presence and photograph it.

Tracking queries go to the carrier's trade desk, not their consumer line. The dispatcher keeps the trade desk numbers on the wall by the phone. Quote our account number and the carrier's tracking number.

If a carrier parcel is overdue by more than 48 hours, the dispatcher raises a trace and tells the customer the same day. Do not wait for the carrier to volunteer information.

Carrier invoices are checked against our handover sheets monthly. Discrepancies go to the operations lead with the sheet references.

Never hand a parcel to a carrier driver who cannot produce a manifest or a collection reference.""",
    ),
    (
        39,
        "Depot-to-depot transfers",
        """The three depots exchange freight twice a day on the trunk runs. Leeds to Hull leaves at 12:30pm and 5pm. Leeds to York leaves at 1pm and 4:30pm. Hull and York do not run a direct trunk; freight goes via Leeds.

Outbound freight for another depot is scanned to the trunk, labelled with the destination depot code and stacked in the trunk lane, never mixed with local routes. The trunk lane is the marked bay nearest the roller shutter.

The trunk driver checks the count against the transfer sheet, signs it, and takes a copy. The receiving depot checks the count on arrival and signs the sheet. Any shortage is noted at the point of receipt, not discovered at the end of the day.

Freight that misses the trunk goes on the next one, and the receiving depot is told so the customer promise can be adjusted. Do not put urgent freight on a later trunk without telling the destination dispatcher.

Transfers are scanned at three points: outbound at origin, on the trunk, and inbound at destination. A parcel with only two scans is treated as missing in transit and searched before it is re-delivered.

The trunk vans carry no local route freight and no customers' cash. They are for transfers, packaging supplies and inter-depot post only.

If a trunk is cancelled, the operations lead decides whether to run a direct van. The cost is charged to the depot that cancelled, which concentrates the mind nicely.""",
    ),
    (
        40,
        "Lost property: parcels, phones and personal items",
        """Lost property is anything found in a van, a cage, the yard or the counter area that is not a live consignment. It goes to the lost property box in the office, not into a drawer or a pocket.

The finder logs the date, place, a description and their initials on the sheet attached to the box. Phones, wallets, keys and documents are logged separately and locked in the safe, because they are the items people come back for.

Customer property found inside a parcel is reported to the dispatcher and photographed before it is sealed in a bag. It is returned to the shipper, not to the customer, unless the shipper says otherwise in writing.

Unclaimed items are kept for 30 days, then disposed of or donated, except documents and ID, which are returned to the issuing address or handed to the police. The disposal is logged with a witness.

If a customer rings about a lost phone or wallet, check the log before saying we do not have it. Ask for a description and a distinguishing detail, but do not read out the full contents of the log.

Drivers hand in anything found in the van at the end of every shift, even a charger or a glove. The van is not a locker.

Repeated items found in the same van usually mean the driver is not clearing the cab. That is a housekeeping conversation, not a lost property one.""",
    ),
    (
        41,
        "GDPR: handling customer data day to day",
        """We hold names, addresses, phone numbers, email addresses, delivery notes and signature images. That is enough to be a data controller under the UK GDPR, and it is enough to cause real harm if it leaks.

Collect only what the job needs. A phone number is needed to arrange delivery; a date of birth is not. Do not add free-text notes about a customer's health, family or finances unless it is directly relevant to the delivery, such as "leave with carer, do not ring bell".

Do not read out a full address or phone number on the radio. Use the consignment number and the house number. If a customer asks you to confirm their details, confirm the postcode and the surname, not the whole record.

Screens are locked when you leave the desk. Paper manifests go in the locked drawer at the end of the shift, and the shredding bin is used for anything with a name and address on it. Do not put manifests in the general waste.

Photos of PODs are for delivery evidence only. Do not keep them on a personal phone, and do not post them in group chats. If a customer's face is in a photo, do not upload it.

A data subject access request is passed to the operations lead the same day. Do not attempt to answer it yourself, and do not delete anything once a request has been made.

A suspected breach, such as a lost handheld or a misdirected email, is reported to the operations lead within one hour. Speed matters more than certainty.

Customer data is never sold, shared with a partner carrier beyond the delivery details, or used for marketing.

Retention is simple and written down. Consignment records, including the POD, are kept for six years for tax and contract purposes. Complaint files are kept for three years. CCTV is kept for 30 days. Paper enquiry sheets are kept for three months and then shredded. Handheld scan data is kept for two years. Anything not on this list is deleted when it is no longer needed, and the administrator checks the retention folder every quarter.

When a customer asks us to delete their data, the operations lead decides whether we can. We usually cannot delete a delivery record that supports an invoice, but we can remove marketing consent and delete the phone number once the job is complete. The decision and the reason are written to the customer.

Staff access to customer records is limited to what the job needs. A driver sees the addresses on their route, not the whole customer database. The operations lead can see everything, and that access is logged.

Laptops and handhelds are encrypted and screen-locked after two minutes. A device left on a desk overnight is a finding in the security walk, and the person responsible is told the next morning.""",
    ),
    (
        42,
        "Subject access and data requests",
        """A subject access request is any request from a person for their own personal data, however it is phrased. "Send me everything you hold on me" and "what do you have on my address" both count. It does not have to mention GDPR.

Log the request the day it arrives, with the date, the requester, the channel and what they asked for. Forward it to the operations lead, who is the nominated contact. Do not forward the request to the whole office.

We have one month to respond, extendable by two months for complex requests. The operations lead decides whether an extension is needed and writes to the requester before the first month is up.

To compile the response, search the order system, the depot inbox, the complaint log and the paper enquiry sheets. Do not search personal phones or personal email. If data exists only in a WhatsApp group, export it to the case file and then delete it from the group.

Redact third-party data: another customer's name, a driver's home address, a witness's phone number. The requester is entitled to their own data, not everyone else's.

Do not charge a fee unless the request is manifestly unfounded or repetitive, and then only with the operations lead's approval.

If the request comes from a solicitor or a claims company, check the authority before releasing anything. A letter is not automatic authority.

Keep a copy of what was sent and when. The log is reviewed quarterly by the operations lead.""",
    ),
    (
        43,
        "Shift handover: dispatch desk",
        """The dispatch desk changes hands at 2pm and 6pm on weekdays. A handover that takes five minutes saves an hour of confusion, so it is done face to face at the desk, not by text.

The outgoing dispatcher covers: routes still out and their expected finish, any parcel not scanned, any customer promised a callback, any vehicle issue, any cash on the van, and anything the next shift should not touch.

Use the handover sheet. It has boxes for route, driver, stops remaining, issues and actions. Write in pen, not pencil, and initial each line. The incoming dispatcher reads it back and asks questions before the outgoing one leaves.

The van tracker is checked against the sheet. If the tracker says a van is at the depot but the driver has not checked in, that is a handover item, not an assumption.

Anything unresolved at 6pm goes to the operations lead by phone if it is urgent, or in the evening email if it is not. The email subject line is "Handover [date]" so it can be found later.

Never leave a customer callback without a named owner. "Someone will call them" is how complaints start.

The paper handover sheets are kept for three months in the desk folder, then shredded. They contain customer names and addresses.""",
    ),
    (
        44,
        "End-of-day reconciliation",
        """At the end of each day the dispatcher reconciles four things: parcels out versus parcels delivered, cash collected versus cash expected, scans versus manifest, and vans back versus vans scheduled.

Parcels: every consignment on the manifest must be in one of these states by 7pm: delivered, attempted, held, returned, or transferred. Anything else is "unaccounted" and is investigated before the dispatcher leaves. The usual cause is a missed scan, and the parcel is usually in the van.

Cash: the COD tin is counted with the driver present. The total is compared with the manifest. Any difference is written on the sheet and signed by both. Do not carry a difference to the next day without a note.

Scans: the dispatcher runs the exception report and checks anything with no scan or a scan out of sequence. A delivery scan before a load scan means someone scanned the wrong label.

Vans: each van is checked back in, the keys hung up, the fuel level noted and any damage recorded. A van that is not back by 7:30pm is a phone call, not a wait.

The reconciliation sheet is signed by the dispatcher and filed. Finance sees the cash line the next morning.

Anything unresolved is handed over in writing. The operations lead reviews the week's exceptions on Monday.""",
    ),
    (
        45,
        "Stock counts and depot inventory",
        """We count stock monthly, on the first Tuesday, and spot-check high-value lines weekly. "Stock" means packaging, labels, uniform, stationery and the contents of the returns shelf, not customer parcels.

The count sheet lists each line, the unit, the expected quantity and the counted quantity. Two people count, one writes, and neither counts the same shelf twice. Discrepancies over 5 per cent are recounted the same day.

Customer parcels in the depot are counted separately against the system, not against the stock sheet. A parcel count that does not match is a missing parcel investigation, not an inventory adjustment.

The returns shelf is counted every Friday because that is where parcels go to be forgotten. Anything over 14 days old is escalated to the operations lead for a decision: return, dispose or deliver.

Packaging stock is reordered when it falls below the reorder level on the sheet, not when it runs out. The reorder levels are set for two weeks of normal volume, which is roughly 500 parcels a day across the three depots.

Adjustments are recorded with a reason and approved by the operations lead. "Stock loss" is not a reason; "damaged in the flood, photos attached" is.

The count is filed and the summary sent to finance by the fifth working day. Repeated shrinkage in one category is investigated, not just reordered.""",
    ),
    (
        46,
        "Packaging supplies: ordering and use",
        """Packaging is ordered centrally by the administrator every second Monday. Each depot sends its usage for the fortnight and any special requirements, such as extra fragile wrap before Christmas.

Standard stock: small, medium and large single-wall boxes, double-wall boxes for fragile and high-value, bubble wrap, paper void fill, fragile tape, plain tape, labels, document wallets, pallet wrap and bags for damaged goods.

Use the smallest box that fits the contents with 5cm of cushioning. Over-boxing wastes money and space on the van; under-boxing causes damage claims that cost more than the box.

Tape the seams fully, top and bottom, in an H pattern. One strip down the middle is not sealed. Fragile tape goes on two faces, not over the address label.

Do not use customer packaging, old boxes with other companies' branding, or boxes that have been used before unless they are clean and structurally sound. A reused box that collapses is still our damage.

Supplies are stored in the rack by the goods door, not on the loading bay or in the aisle. The warehouse operative owns the rack and tells the administrator when a line is low.

Staff may take a small amount of packaging for personal use only with the operations lead's approval, and it is logged. Taking a roll of tape home without asking is petty theft, and it is treated as such.

Returns from customers are repacked in new packaging before they go back on the van.""",
    ),
    (
        47,
        "Printer and label troubleshooting",
        """The label printer by the dispatch desk is the most shouted-at piece of equipment in the building. Most faults are one of five things, and all five are fixable without a technician.

First, check the power and the cable. The printer has a separate power brick that gets kicked. Second, check the media: the label roll must be threaded under the guide and the sensor must see the gap between labels. Third, check the ribbon if it is a thermal transfer model; a wrinkled ribbon prints stripes.

Fourth, run a test label from the printer menu, not from the app. If the test prints, the printer is fine and the problem is the print job. Fifth, check the queue on the PC: a stuck job blocks everything behind it. Cancel all jobs, restart the print spooler, and try again.

Labels printing blank usually mean the labels are in the wrong way round, thermal side down. Labels printing faintly mean the print head needs cleaning with an alcohol wipe, with the printer off and cooled.

If the printer is dead and there is no spare, print to the office laser on plain paper, put the paper label in a document wallet and tape it to the parcel. Record the consignment as "manual label" so the scan history makes sense.

Do not hit the printer, and do not open the print head while it is hot. A replacement printer is kept in the office cupboard, and the administrator knows where the spare labels are.""",
    ),
    (
        48,
        "Route sequencing: how the plan is built",
        """Routes are built the evening before, from the orders confirmed by 6pm. The planner sorts by depot, then by area, then by priority, then by time window. The result is a route sheet that the driver can follow without rethinking it at every junction.

Priority order is: medical and care supplies, perishables, business customers with a stated cut-off, timed and premium deliveries, then standard residential. Within a priority band, group by street or estate so the driver is not crossing the city twice.

Time windows override geography. A before-10am delivery in Headingley goes before a standard parcel two streets away, even if it means a longer drive. The planner notes the reason on the sheet so the driver does not "improve" it.

Each route has a target of 55 to 70 stops for a van and a driver, depending on density. Leeds city centre routes run closer to 45 because of parking and walking. Rural York routes can run to 40 with longer drives.

The route sheet shows stop number, address, consignment, time window, priority flag, parcel count and any delivery note. It does not show the customer's phone number in full; the driver uses the handheld to call.

Drivers may reorder stops for a good reason, such as a road closure or a customer asking for a later slot, but must tell the dispatcher. Silent reordering breaks the ETA calculations and the customer messages.

The planner reviews route performance weekly: stops per hour, miles per stop, late finishes.

Live re-planning is different from planning. When a van breaks down, a road closes or a driver goes home sick, the dispatcher rebuilds the remainder of the route by hand, starting with the unstarted stops and the highest-priority parcels. The rule is to protect the promises already made to customers rather than the order on the sheet. If a route has to be cut, the dispatcher rings the affected customers before the driver reaches them, not after. A customer who is told at 10am that their parcel will not come today is disappointed; a customer who waits in all day and then rings the depot is a complaint.

The planner also keeps a swing list of stops that can move to another route without breaking a promise: standard residential parcels with no time window, in areas covered by two routes. On a bad day, the swing list is what keeps the late rate down. It is reviewed weekly and refreshed whenever a new estate or business park opens.""",
    ),
    (
        49,
        "Loading the van: order and weight",
        """Load in reverse delivery order: the last stop goes in first, against the bulkhead, and the first stop goes in last, by the door. This sounds obvious and is ignored every week.

Heavy items go low and forward. Fragile items go high or in the rack. Chilled and frozen go in the chiller last. High-value items go in the lockable cage. Nothing goes on the passenger seat except a small fragile parcel or the driver's clipboard.

Distribute weight evenly across the axle, not all on one side. A van loaded to one side handles badly and wears its tyres unevenly. The maximum payload is on the plate inside the door; a 3.5-tonne van typically carries around 1,200 to 1,400kg, and the plate is the authority, not the handbook.

Do not stack above the height of the bulkhead or block the rear doors from opening fully. Do not load loose items on top of the wheel arches where they can fall into the footwell.

Use straps or the cargo net for anything that can slide. Cages are secured with the brake or against the bulkhead.

The driver checks the load before leaving the yard: doors closed, load secure, nothing on the floor behind the seat. The warehouse operative signs the load sheet.

If a route is overloaded, tell the dispatcher before departure, not at the third stop. The fix is a second run or moving stops to another route, and it is much cheaper before the van leaves.""",
    ),
    (
        50,
        "Daily walkaround vehicle check",
        """Every driver completes a walkaround check before the first delivery of the day. It takes eight to ten minutes and it is recorded on the sheet in the cab, not remembered.

Check the tyres first: pressure by gauge once a week, condition every day. Look for cuts, bulges and objects in the tread. Check the spare and the jack. Then lights: headlights, indicators, brake lights, hazards and the beacon if fitted. Ask a colleague to help with the brake lights, or use the wall of the loading bay.

Check the fluids: oil, coolant, screen wash, brake fluid. Check the wipers for splits. Check the mirrors and the windscreen for chips. Check the doors, the roller shutter and the tail lift if fitted. Operate the tail lift through a full cycle before loading.

Inside: seatbelts, horn, dashboard warning lights, handbrake, and the load area for damage. Check the fire extinguisher and the first aid kit are present and in date.

Note the odometer and the fuel level. Report any defect on the sheet and tell the dispatcher before leaving. A defect that affects safety, such as a brake warning light or a damaged tyre, means the van does not move until it is fixed.

Minor defects, such as a blown interior light, are logged and fixed within the week. Do not sign a sheet you have not actually done; the tracker knows when the van moved.

The completed sheets are handed in weekly and kept for 15 months.

Winter adds four checks: the battery, the lights including the fog lights, the screen wash strength and the tyre tread. A battery that struggles on a cold morning will fail at the furthest point of the route, so it is tested at the first sign of slow cranking rather than jump-started every morning. Screen wash is mixed for minus 10 degrees from November, not topped up with water. Tyres below 2mm are replaced before the cold snap, not after the first slide.

The walkaround is also the moment to check the load area for yesterday's strapping, a stray parcel under a cage, or a spill that has dried into the floor. A clean load floor makes the whole day faster, and it is the driver's space to keep.""",
    ),
    (
        51,
        "Vehicle defects: reporting and prohibition",
        """A defect is anything that makes the vehicle less safe, less legal or less reliable. It is reported the moment it is noticed, not at the end of the shift.

Defects fall into three groups. Red: brakes, steering, tyres, lights, load security, anything that makes the vehicle dangerous. The van is stopped, the dispatcher is told, and the load is transferred. Amber: wipers, washers, a noisy bearing, a warning light that is not safety-critical. The van may finish the day if the operations lead agrees, and is booked in within 48 hours. Green: cosmetic damage, a rattle, a worn mat. Logged and fixed at the next service.

The driver writes the defect on the sheet and tells the dispatcher by phone, not just by text. The dispatcher logs it in the defect book and tells the operations lead for red and amber items.

A red defect is a prohibition: the van does not leave the yard, and no one drives it "just to the garage" unless the garage is on site. Recovery is arranged.

Defects reported by customers or members of the public, such as a brake light out, are treated as red until checked.

The defect book is reviewed every Monday. Repeat defects on the same van trigger a garage inspection, not another repair. Three red defects on one van in a quarter takes it off the road for a full check.

Never clear a warning light by disconnecting the battery. That is a safety issue and a disciplinary one.""",
    ),
    (
        52,
        "Van cleanliness and cab housekeeping",
        """The van is a workspace and a shop window. It is cleaned inside at the end of every shift and washed outside once a week, more often in winter when the roads are salty.

End of shift: remove all packaging, straps, gloves, cups and paperwork. Sweep the load floor. Wipe the dash and the steering wheel. Check the footwells for parcels that have slid under the seat. Empty the bin bag into the depot bin, not the yard.

Weekly: wash the exterior, clean the windows inside and out, and check the lights are clean. In winter, wash the wheel arches and the underside to slow corrosion.

Do not eat hot food in the cab. A coffee cup is fine if it has a lid and is removed at the end of the shift. Do not smoke in any company vehicle, including with the window down.

No air fresheners hanging from the mirror, no stickers on the glass, no personal items left on the dash. The van is not a locker and not a bedroom.

Report stains, spills and smells to the dispatcher so the valet can deal with them. A spill in a chiller compartment is a food safety issue, not just a smell.

The weekly check sheet is signed by the driver and countersigned by the warehouse operative. A van that fails the check twice in a month is valeted at the depot's cost and the driver is spoken to.""",
    ),
    (
        53,
        "Driver conduct and customer-facing behaviour",
        """A driver is the only person most customers ever meet from SwiftRoute, so their conduct is the brand. The standard is simple: be on time where you can, be polite where you cannot, and never make the customer feel stupid.

Knock or ring once, step back from the door, and wait at least two minutes. Do not peer through windows, do not rattle the letterbox, and do not walk round the back of a house uninvited. If there is a bell marked "deliveries", use it.

Greet the customer, say the company name and what you are delivering. Ask where they would like the parcel if it is heavy. Do not comment on the state of the property, the customer's car, their children or their dog.

Never argue about a parking ticket, a delay or a missing parcel at the door. Take the details, apologise for the experience, and pass it to the dispatcher. The doorstep is not the place to settle a dispute.

Do not accept tips, gifts or a cup of tea beyond a glass of water. A small box of chocolates at Christmas is fine to accept with thanks, but it goes in the staff room, not home.

Mobile phone use is hands-free only and never while manoeuvring. No filming, no photos of customers, no social media posts about the round.

If a customer is aggressive or threatening, leave. Ring the dispatcher from the van, note the address, and the operations lead decides whether to deliver again or return the parcel. Nobody is paid to be shouted at.""",
    ),
    (
        54,
        "Driving hours, breaks and tiredness",
        """Van drivers are subject to GB domestic driving rules, not the EU HGV rules, but the principles are the same: do not drive tired, and take the breaks you are entitled to.

The working day is planned at 9 hours including a 30-minute unpaid break. Drivers should not be on the road for more than 5.5 hours without a break of at least 30 minutes. The handheld prompts a break, but the prompt is a reminder, not the law.

A break means out of the driving seat, away from the wheel, ideally walking about. Sitting in the cab with the engine off is not a proper break and does not count.

If a route is running long, tell the dispatcher before the break is due, not after. The dispatcher can move stops or extend the day with overtime. Skipping a break to finish early is not allowed.

Tiredness: if you feel sleepy, stop somewhere safe, open a window, get out and walk, and ring the depot. Do not push on to the next stop. A 15-minute delay is cheaper than a crash.

Maximum shift length is 11 hours including breaks, and 10 hours of driving. Anything longer needs the operations lead's approval and is recorded.

Night driving is limited to the Christmas period and pre-booked trunk runs. Drivers on a night trunk do not then do a day route.

The tracker records driving time, but the driver's own record on the timesheet is the primary record.""",
    ),
    (
        55,
        "What counts as a delivery attempt",
        """An attempt is a genuine effort to hand the parcel to someone at the address. It is not a drive-past, a scan from the street, or a card posted through the door without knocking.

A genuine attempt requires: arrival at the correct address, a knock or ring at the door, a wait of at least two minutes, an attempt to call the number on the manifest if there is one, and a card if there is no answer. The scan is taken at the door, not at the van.

If the address is a flat, ring the flat buzzer and, if there is no answer, try the communal entrance and any intercom for the building. Do not buzz every flat. If there is a concierge or a shop below, ask whether they will take it, but only if the customer has not said otherwise.

If the address is a business, ask at reception. If reception will not take it, ask for the named person. If they are not available, card it and note the name of the person you spoke to.

If the customer is in but refuses the parcel, that is a refusal, not a failed attempt. Record the reason in their words and take the parcel back.

If access is impossible, such as a locked gate with no answer, that is an attempt only if you have rung the number and waited. Photograph the gate and the card.

Three "attempts" at the same address in one day is not three attempts. It is one attempt and two drive-pasts, and it will show up in the audit.""",
    ),
    (
        56,
        "Business and residential deliveries",
        """Business deliveries follow different rules from residential ones, and mixing them up causes most of the "we never got it" disputes.

For a business, deliver to the reception or the mailroom, and get a signature from a named person. Do not leave a parcel on a desk, in a corridor or with a random employee who happens to be passing. If reception is closed, try the side door or the loading bay before carding.

Business addresses have opening hours, and the route sheet shows them. A business that closes at 4pm should be an early stop, not the last one. If the route plan puts it late, the dispatcher moves it.

For a residential address, deliver to the door, not to a neighbour unless the customer has agreed. A neighbour delivery needs the neighbour's agreement at the time and a note of the house number.

Business parks often have a central post room that will sign for everything. That is acceptable if the post room is staffed and the parcel is logged. A shared post room with an open door and no staff is not.

Schools, hospitals and care homes have their own rules, usually a central receiving point. Always ask at reception, never go wandering to find a department.

If a business refuses to sign because "we don't sign for things", ask for a name and note it, and photograph the handover. If they still refuse, take the parcel back and tell the dispatcher.

Residential deliveries after 8pm are avoided unless the customer has asked.""",
    ),
    (
        57,
        "Multiple-parcel consignments",
        """A consignment can contain more than one parcel, and the whole consignment must arrive together unless the customer has agreed otherwise. Partial deliveries are a common source of complaints because the customer signs for one box and assumes the rest are coming.

Check the parcel count on the manifest before leaving the van. If the manifest says three and you have two, search the van before knocking. The third is usually under a cage or behind the bulkhead.

At the door, tell the customer how many parcels there are and ask them to check. "There are three here for you" is better than handing over two and saying nothing.

If one parcel is missing, do not deliver the rest as a complete job. Either deliver what you have with a clear note that the rest follows, or hold the whole consignment. The dispatcher decides, and the customer is told the same day.

If the customer signs for three and only two are delivered, the POD is wrong and the missing parcel investigation starts on the back foot. Count aloud with the customer.

Multi-parcel consignments are loaded together, labelled with the same consignment number and a parcel count, for example "2 of 3". If the labels do not show the count, the warehouse operative writes it on with a marker.

Oversized consignments that need two trips are booked as two jobs, not one, so the second trip is not invisible in the route plan.""",
    ),
    (
        58,
        "Scan points and scan discipline",
        """Every parcel is scanned at fixed points, and the scan history is the spine of the whole operation. A missing scan is not a paperwork problem; it is the reason a customer cannot be told where their parcel is.

The scan points are: received at depot, loaded to van, out for delivery, delivered or attempted, and returned to depot. Transfers add outbound trunk, on trunk and inbound trunk. Collections add collected from customer.

Scan at the point of the event, not later. A delivery scan taken back at the van is a lie about the time and the location, and the geotag proves it. If the handheld will not scan at the door, note the time and scan as soon as it works, and tell the dispatcher.

Never scan a parcel you have not physically handled. Never scan a whole cage to "save time"; the scan is per parcel. Never scan a parcel as delivered because it is on the van and you are sure it will be delivered.

If a label will not scan, type the number manually and note "manual entry" in the notes. If the label is damaged, photograph it and use the consignment number from the manifest.

Duplicate scans are corrected by the dispatcher, not by the driver. Do not try to cancel a wrong scan by scanning something else.

The exception report runs at 6pm and lists parcels with no scan or an impossible sequence. Anything on the list is resolved before the dispatcher goes home.""",
    ),
    (
        59,
        "Handheld scanner: common faults",
        """The handheld is the driver's main tool and it fails at the worst moment. Most faults have a simple fix, and the first rule is: do not reboot in the middle of a route unless you have to.

Screen frozen: hold the power button for 10 seconds to force a restart. The queue is saved, so a restart does not lose scans. Wait for the home screen before scanning again.

Will not scan: clean the window with a dry cloth, check the battery is above 20 per cent, and try the manual entry. Bright sunlight can stop the scanner reading; shade the label with your hand.

Battery flat: the van has a charger and a spare battery in the glovebox. Swap the battery, do not plug the handheld into a phone charger, which is too slow.

No signal: the handheld queues scans locally and syncs when it can. Keep scanning. Do not leave the van in a dead spot waiting for a bar to appear.

Sync failed: bring the handheld to the dispatch desk at the end of the shift, dock it, and tell the dispatcher. Do not re-scan the day's parcels to force a sync.

Lost or damaged handheld: report it immediately. It contains customer data, so it is a data breach question as well as an equipment question. The operations lead decides whether to wipe it remotely.

A handheld that fails three times in a month is swapped out, not repaired again.""",
    ),
    (
        60,
        "Returns collections from customers",
        """A returns collection is booked by the shipper or by customer service, and it is a separate job from a delivery. It needs its own consignment number and its own scan.

Before collecting, check the paperwork: what is being collected, how many items, whether it is packaged, and whether the customer has the returns label. If the customer has no label and the shipper has not provided one, do not collect; ring the dispatcher.

Inspect the item at the door. If it is damaged, note the damage and photograph it before it goes on the van. If it is not what the shipper described, note the difference and ring the dispatcher before accepting it.

Get a signature from the customer for the collection, and leave a receipt if the shipper has provided one. The customer should never be left without proof that the item went back.

Returns go in a separate cage, labelled RETURNS, never mixed with outbound parcels. They are scanned as collected, then as returned to depot, then as transferred to the shipper or disposed.

Returns are held at the depot until the next scheduled transfer to the shipper, and never longer than five working days. That gives the shipper time to confirm the collection. Anything still on the returns shelf after 14 days is escalated to the operations lead for a decision.

A customer who wants to return something without a booking is directed to the shipper, not taken on the spot. We do not create returns at the door.

Returns of high-value items follow the same two-person rule as deliveries.""",
    ),
    (
        61,
        "Returns to sender: paperwork and timings",
        """Return to sender starts when the parcel has been held for 7 days with no successful delivery and no contact from the customer, or immediately when the shipper asks for it.

The dispatcher checks the consignment history first: were there genuine attempts, was the customer contacted, was a safe place offered. A return to sender after one attempt is a complaint waiting to happen, so the history is reviewed before the return is booked.

The return is scanned as "returning to sender" and moved to the returns cage with a label showing the shipper, the original consignment number and the reason. The shipper is notified by email the same day, with the reason and the date the parcel will go back.

Return carriage is chargeable to the shipper unless the failure was ours. The dispatcher notes the charge decision on the return record; finance applies it.

Parcels are returned on the next trunk that goes in the right direction, or by the carrier that brought them in if that is cheaper. Do not hold returns indefinitely to fill a trunk.

The shipper has 14 days from notification to collect or arrange redelivery. After that, the parcel is disposed of or sold to cover costs, and the shipper is told in writing before disposal.

Returns of perishables are not held at all. They go back the same day or are disposed of with a photo and a note.

The returns shelf is cleared every Friday and the count checked against the system.""",
    ),
    (
        62,
        "Customer collection from the depot",
        """Depot collection is free, fast and usually the best answer to a failed delivery. The customer can collect from Leeds, Hull or York during counter hours, but the parcel must be at that depot.

When booking a collection, confirm the depot, the opening hours, the consignment number and what the customer needs to bring. Photo ID is required, and the name must match the consignment or the customer must have the shipper's authority.

Give the customer a collection reference and tell them the parcel will be ready after a specific time, usually two hours after the request. Do not promise "now" unless the parcel is already on the collection shelf.

At the counter, the operative checks the ID, finds the parcel, and asks the customer to sign the collection sheet. The parcel is scanned as collected at the counter. If the customer is collecting for someone else, the authority is noted on the sheet.

Parcels are held for 7 days from the failed delivery, then returned to sender. The customer is told this at the time of booking, and again in the collection text.

Uncollected parcels are checked daily and the customer is called on day 5 as a reminder.

Collections of high-value items need the same ID check and a second signature from the operative. Cash on delivery parcels are paid at the counter before handover.

The counter does not accept parcels for delivery from members of the public unless a booking exists.""",
    ),
    (
        63,
        "Counter service standards",
        """The counter is the public face of the depot. Keep it clear, clean and staffed. A customer should be acknowledged within 30 seconds of arriving, even if you are on the phone.

Greet with the depot name and your name. Ask for the consignment number or the postcode. If the customer does not have either, search by surname and address, and ask for ID before showing any record.

Keep the conversation about the customer in front of you. Do not take a personal call at the counter, and do not continue a conversation with a colleague over a customer's head.

Have the paperwork ready: collection sheet, pen, receipt book, COD tin, and the returns labels. A counter that has to hunt for a pen looks chaotic.

Explain charges before taking payment. Give a receipt for every cash payment and every charge, even a small redelivery fee.

If a customer is angry, lower your voice rather than matching theirs. Offer a seat if there is one, and take the details to the back office if the conversation is going to be long.

Do not discuss other customers, drivers or internal problems at the counter. "The driver is useless" is never an acceptable sentence in front of a customer.

At the end of the day, reconcile the cash, file the collection sheets, and leave the counter clear for the opener.""",
    ),
    (
        64,
        "Missed collection from a shipper",
        """A missed collection is a failed job before it has even become a parcel, and shippers judge us on it more harshly than a late delivery. Treat it as urgent.

When the driver arrives and the goods are not ready, the driver waits 10 minutes, calls the shipper's contact, and if there is still nothing, rings the dispatcher. The dispatcher tries the shipper once more, then records the collection as missed with the reason and the time.

The shipper is told the same day, by phone if possible, with a rebooking slot. Do not leave it to the next scheduled collection without telling them.

If the goods are ready but the paperwork is missing, the driver can wait while the shipper completes it, up to 15 minutes. Beyond that, it is a missed collection and a rebooking.

If the goods are ready but the driver cannot load them safely, for example a pallet that needs a tail lift the van does not have, the collection is refused and the operations lead is told. This should have been caught at booking.

Missed collections are reviewed weekly. A shipper who misses three in a month is contacted by the operations lead to agree a better collection window, not blamed.

The driver's waiting time over 20 minutes is recorded on the timesheet as unpaid waiting with the reason.""",
    ),
    (
        65,
        "Inbound receiving at the warehouse",
        """Inbound freight arrives by trunk, by carrier or by shipper drop-off. Every delivery is checked before it is signed for, and the check is the warehouse operative's responsibility.

Trunk: the driver hands over the transfer sheet. The operative counts the parcels against the sheet, checks for damage, and signs for the count received. A short count is written on the sheet before signing, with the trunk driver's initials beside it.

Carrier: same process, using the carrier's manifest. Do not sign "goods received in good order" unless they are. Sign "received [number] parcels, [number] damaged" and photograph anything damaged.

Shipper drop-off: the shipper waits while the goods are counted and scanned in. Give a receipt with the count and the time.

Damage found at receiving is photographed on the bay before the parcel is moved. Leaking or broken parcels go straight to quarantine, not to the put-away area.

Received parcels are scanned in within 30 minutes of arrival. A parcel sitting unscanned on the bay is invisible to the customer and to the dispatcher.

The receiving bay is cleared by the end of each shift. Nothing is left on the floor overnight, and nothing is stacked in front of a fire exit.

Discrepancies are reported to the dispatcher the same day, and to the operations lead if the value is significant or the same shipper is repeatedly short.""",
    ),
    (
        66,
        "Put-away, bay labels and location accuracy",
        """Every parcel has a home in the warehouse, and the system must know where that home is. A parcel in the wrong bay is effectively lost.

Put-away is by destination depot, then by route, then by cage. Leeds R-01 and R-02 have separate cages. Hull R-03 and R-04 share a bay but separate cages. York R-05 has its own bay because the volume is lower.

Bay labels are large, black on white, at eye level, and replaced when they fade. A missing label is reported to the warehouse operative the same shift. Handwritten labels are acceptable temporarily if they are legible and dated.

Scan to the bay, not just to the depot. The scan is the location record. If the scanner is down, write the bay on the manifest and scan when it is fixed.

Cages are labelled with the route and the date. A cage that is full is closed with a lid or a strap and moved to the dispatch lane; it is not left in the aisle.

The warehouse is walked at the end of each shift to check that every cage is in its bay and every bay label is visible. Anything on the floor is put away or quarantined.

Location accuracy is audited weekly by picking five random consignments and finding them within two minutes. Less than four out of five is a process problem and is reviewed with the operations lead.""",
    ),
    (
        67,
        "Cages, totes and equipment care",
        """Cages and totes are expensive and they disappear. Each depot starts the month with a known count, and the count is checked at the end of the month.

Cages are for parcels, not for rubbish, not for sitting on, and not for storage of packaging. A cage with a broken wheel is tagged and taken out of service; it is not dragged across the yard, which is how the wheel broke.

Totes are stacked no more than five high when empty and three high when loaded. Overstacking cracks the base and the next person gets a lap full of parcels.

Do not take cages home, to another depot, or to a customer site unless they are being used for a transfer and will come back on the same run. Cages that leave and do not return are chased by the operations lead.

The cage count at each depot is reconciled with the trunk sheets weekly. A shortfall of more than five is investigated before the next order.

Cleaning: cages are wiped monthly, and any cage that has carried a leaking parcel is cleaned and disinfected before reuse.

Damaged equipment is reported, not hidden. A tag on the cage is better than a colleague finding out the hard way.

Equipment that is repeatedly lost or damaged at one depot is a supervision issue, and the operations lead deals with it.""",
    ),
    (
        68,
        "Pallets, tail lifts and heavy goods",
        """Pallets are the heaviest thing we handle and the most likely to hurt someone. A standard pallet can weigh 1,000kg; nobody lifts one by hand, and nobody "just tips it".

Pallets are moved with a pallet truck on level ground. The warehouse operative is trained on the truck and on the tail lift. Drivers are trained on the tail lift only if their route carries palletised freight, and the training is recorded.

Before using a tail lift: check the rated capacity on the plate, check the hydraulic fluid for leaks, and operate it through a full cycle with no load. Never stand under a raised tail lift, and never ride on it.

Loading a pallet onto a tail lift: the pallet must be stable, wrapped and within the capacity. The driver stands to the side, not behind the pallet, and uses the controls from the ground where possible.

Delivering a pallet: the customer must have a hard, level surface. A gravel drive or a slope is a refusal; the pallet goes back. Do not push a pallet up a kerb.

Two-person delivery applies to any pallet over 250kg or any item that cannot be safely handled by one person. The second person is named on the manifest.

If the tail lift fails mid-delivery, lower the load safely, secure it, and ring the depot. Do not attempt to repair it at the roadside.""",
    ),
    (
        69,
        "Opening and closing checklist",
        """The opening and closing checklists are laminated and hang by the office door. They are ticked, not just read, and the sheet is kept for three months.

Opening: arrive, check the exterior for damage, unlock the pedestrian door, disarm the alarm, walk the building, check the fire exits are clear, check the yard gate and roller shutter, switch on the warehouse lights, check the chiller temperature, print the route sheets, check the phone line and the internet, and note anything unusual on the sheet.

Before the first van leaves: confirm the drivers have their manifests, the handhelds are charged, the fuel cards are in the vans, the yard is clear and the gates are open. The opener signs the sheet at 6:30am.

Closing: check every van is back or accounted for, check the COD tin, walk the warehouse, check the chiller, clear the loading bay, lock the roller shutter, lock the yard gate, check the toilets and the canteen, set the alarm, and wait for the confirmation tone.

If a driver is still out at closing time, the closer stays or hands the responsibility to the operations lead in writing. The building is never left open for a driver who might come back.

Anything found during the walk is noted and, if urgent, phoned to the operations lead. A leak, a break-in or a fire risk is not a note on a sheet.

The opener and closer sign and date the sheet. An unsigned sheet is treated as not done.""",
    ),
    (
        70,
        "Fire safety and evacuation",
        """The assembly point at Leeds is the far corner of the car park, by the fence. At Hull it is the pavement outside the tyre fitting business, and at York it is the corner of the print shop car park. These are on the notices by every exit.

On hearing the alarm: stop work, leave by the nearest exit, do not collect belongings, do not use the lift (there is not one), and close doors behind you if it is safe. Go to the assembly point and stay there.

The fire marshal for each shift is named on the rota. They sweep the warehouse, the toilets and the canteen, then report to the assembly point and confirm to the operations lead that everyone is accounted for.

Do not re-enter the building for any reason until the fire service or the operations lead says it is safe. Not for a phone, not for a parcel, not for the van keys.

Fire exits are kept clear at all times. Nothing is stored in front of an exit, and the push bars are tested weekly by the warehouse operative. A blocked exit is corrected immediately, not at the end of the shift.

Extinguishers are checked monthly and serviced annually. Staff are shown how to use them, but the instruction is always: raise the alarm first, then leave. Only tackle a small fire if you have a clear escape route.

Hot work, such as welding or grinding, is not permitted in the depot. Contractors doing hot work need a permit from the operations lead.

Smoking is outside only, at the marked point, away from the roller shutter.""",
    ),
    (
        71,
        "First aid and reporting an injury",
        """Each depot has at least one trained first aider on every shift, named on the rota. The first aid kit is by the office door, and the accident book is in the office drawer.

For a minor injury, such as a cut or a strain, the first aider treats it, records it in the accident book, and tells the operations lead. The record includes the time, what happened, what was done, and whether the person returned to work.

For a serious injury, call 999 first, then the operations lead. Do not move the casualty unless they are in immediate danger. Send someone to the gate to meet the ambulance.

For an injury to a member of the public, however minor, the operations lead is told immediately and the incident is recorded. This includes a customer tripping on the step or a driver's van clipping a wing mirror.

The accident book is reviewed monthly. Any pattern, such as repeated cuts in the same part of the warehouse, leads to a change in procedure or equipment, not a telling-off.

Nobody is disciplined for reporting an injury. Hiding one is a disciplinary matter, because it puts everyone else at risk and it invalidates insurance.

First aid kits are checked monthly and restocked by the administrator. Missing gloves or dressings are replaced, not borrowed from another kit.

If you are unsure whether something needs first aid, ask. It is always better to fill in a form than to explain later why you did not.""",
    ),
    (
        72,
        "Lone working",
        """Lone working happens on early openings, late closings, rural routes and weekend collections. It is allowed, but it is planned, not accidental.

Before working alone, tell someone: the operations lead, the dispatcher, or a colleague at another depot. Give your location, what you are doing and when you expect to finish. If you are on a route, the tracker is the record, but a phone call at the start and end of the remote section is still required.

Lone workers do not enter a customer's property, do not go into a cellar or a loft, and do not attempt a repair on a vehicle in an isolated place. If a job feels wrong, leave and ring the depot.

The check-in rule is every two hours for depot lone working and at the end of any rural section for drivers. A missed check-in means the dispatcher rings you, then your emergency contact, then the operations lead.

Personal alarms are in the office and can be borrowed for late shifts. They are checked monthly.

The depot's lone working risk assessment is reviewed annually and after any incident. It covers lighting, phone signal, access and the nearest help.

If you are alone and someone aggressive arrives, do not try to reason with them. Lock the office, ring the operations lead or the police, and stay on the line.

Nobody is expected to put themselves at risk to protect a parcel. The parcel is insured; you are not replaceable.""",
    ),
    (
        73,
        "Driving standards and telematics",
        """Every van has a tracker that records speed, braking, acceleration, idling and location. It is there to protect the driver in a dispute as much as to monitor, but it is monitoring.

The thresholds that trigger a review are: more than 5mph over the limit for more than 30 seconds, harsh braking more than three times in a shift, harsh acceleration more than five times, or idling for more than 10 minutes with the engine on.

A single event is a conversation. Three in a month is a coaching session with the operations lead. A pattern across a route is reviewed as a route design problem, because a route that forces a driver to speed is a badly planned route.

Speed limits on residential streets are 20 or 30, and the tracker knows the difference. The depot yard limit is 5mph, walking pace, and there is no exception for being late.

Drivers do not use the tracker as an excuse to drive slowly to make overtime. Neither do they race to finish. The plan is the plan.

Telematics data is kept for 90 days and used for insurance claims, route reviews and driver coaching. It is not shared with other drivers or used in the group chat.

If the tracker is faulty, report it. A van with no signal is a van that cannot be located in an emergency.

Fuel-efficient driving is part of the standard: smooth acceleration, engine off when stationary, correct tyre pressures.""",
    ),
    (
        74,
        "Speeding, parking and traffic penalties",
        """A penalty notice for a company vehicle arrives at the depot, not at the driver's home. The administrator logs it the day it arrives and identifies the driver from the tracker and the route sheet.

The driver is told within two days and asked to confirm who was driving. The notice is then transferred to the driver, who is responsible for the fine and any points. Do not ignore a notice; ignoring it doubles the fine and can lead to a court summons.

Parking tickets are different. A parking ticket incurred while delivering is reviewed by the operations lead. If the driver was in a legitimate loading bay and the signage was unclear, the depot may appeal and pay. If the driver parked on a double yellow to save a walk, the driver pays.

Appeals are made within the deadline on the ticket, with photos and a short explanation. The administrator keeps a copy of every appeal and its outcome.

Three parking tickets in a quarter for the same driver triggers a conversation about route planning and parking options, not just a bill.

The clean air zone and congestion charges are paid by the depot for company vehicles on company business. Drivers do not pay them personally, but they must not drive into a charging zone for a non-work reason.

Speeding in the depot yard is treated as a safety matter, not a traffic matter, and is dealt with by the operations lead.

The penalty log is reviewed monthly and the totals reported to the director.""",
    ),
    (
        75,
        "Clean air zone and congestion charges",
        """Leeds and York both have clean air measures, and the rules change, so the dispatcher checks the current position at the start of each month rather than relying on memory.

Our vans are mostly Euro 6 diesel and fall outside the daily charge, but older hire vans and some agency vehicles do not. The registration is checked against the zone's vehicle checker before a hire van is used on a city centre route.

Charges are paid by the depot account, not by the driver. The cost is coded to the route so the operations lead can see which routes are expensive to run. A route that pays a daily charge every day is reviewed for a different vehicle.

Do not avoid a charge by parking outside the zone and walking a mile with a trolley. The time cost is higher than the charge, and the customer experience is worse.

If a charge notice arrives for a vehicle we thought was exempt, the administrator checks the registration and the date before paying. Some notices are for the wrong vehicle or the wrong day.

The charges are passed through to account customers where the contract says so. Ad hoc customers are quoted a price that includes the charge; it is not added as a surprise at the door.

Drivers are told which routes enter a charging zone so they do not take a detour into one for a coffee.

The zone map is pinned by the dispatch desk and updated when the rules change.""",
    ),
    (
        76,
        "Mileage and expense claims",
        """Expenses are for things you paid for on company business that the company should have paid for. They are not a top-up to pay.

Claimable: mileage in your own car when authorised, parking while on a delivery, a phone call made from a personal phone when the depot phone was unavailable, and a meal when a shift runs more than two hours beyond the planned finish. Not claimable: commuting, a coffee on a normal shift, a parking ticket from illegal parking, or fuel for a company van on a personal card without approval.

Mileage is paid at the approved rate per mile, with the route and the reason on the claim. A claim without a reason is returned, not paid.

Receipts are required for anything over five pounds. Photograph the receipt at the time, because thermal paper fades within weeks.

Claims are submitted monthly with the timesheet, by the 20th. Late claims are paid the following month. The administrator checks the claim against the tracker and the route sheet where relevant.

Claims that look inflated, such as mileage for a journey the tracker shows was done in a company van, are queried with the driver before payment. This is a query, not an accusation, unless a pattern emerges.

The operations lead approves claims; finance pays them. The director approves anything over 200 pounds.

Expenses are reviewed quarterly for patterns, such as one route consistently claiming parking when others do not.""",
    ),
    (
        77,
        "Payroll cut-off and payslips",
        """Pay is monthly, on the last working day of the month. The cut-off for changes is the 20th. Anything after that, including overtime and expenses, is paid the following month unless the operations lead authorises an off-cycle payment.

Payslips are issued by email, password-protected, to the address on file. If you have not received yours by the 28th, tell the administrator. Do not ask a colleague to forward theirs.

Check your payslip: basic pay, overtime, holiday pay, deductions and any sick pay. Query errors within two weeks of the pay date. The administrator investigates, and genuine errors are corrected in the next run with a note.

Tax codes are set by HMRC. If your code looks wrong, the administrator can help you contact HMRC, but cannot change the code themselves.

Bank details changes are made in writing, with a copy of a bank statement or a bank letter. Verbal changes are not accepted, and email changes are confirmed by a phone call to the number on file.

P60s are issued by the end of May, and P45s within a week of leaving.

Pay is confidential. Discussing your pay with colleagues is your choice, but the company does not publish individual figures, and the administrator will not discuss one employee's pay with another.

Queries about pay go to the administrator, not to the operations lead, unless the query is about overtime approval.""",
    ),
    (
        78,
        "New starter IT and system access",
        """Every new starter needs accounts before their first shift, and every leaver needs them closed on their last day. The administrator keeps the list.

Accounts needed: depot email, the order system, the handheld app, the shared calendar, the rota system, and the phone system if they answer calls. Drivers also need the route app and the POD upload.

Accounts are created by the administrator, who sets a temporary password and requires a change at first login. Passwords are not shared, written on a sticky note, or sent in a group chat. The temporary password is given in person or by phone.

Access is role-based. A driver does not need finance access. A warehouse operative does not need the customer complaint log. If someone asks for access they do not obviously need, the operations lead approves it.

Shared logins are not allowed. The counter login is for the counter, and the person using it logs in with their own account.

On leaving, the account is disabled at the end of the last shift, the email is set to auto-reply for two weeks, and the manager is sent any files they need. Keys, fobs, handhelds and uniform are returned on the last day.

A lost device is reported immediately so it can be wiped. This includes a personal phone with company email on it.

The access list is reviewed every quarter. Accounts for people who have left or changed role are the most common audit finding.""",
    ),
    (
        79,
        "Stationery, office supplies and the kitchen",
        """Office supplies are ordered by the administrator every second Monday, from the list on the cupboard door. Write what you need on the list before you take the last one, not after.

Stocked: pens, markers, printer paper, label rolls, document wallets, sticky notes, folders, staplers, scissors, tape, batteries, first aid refills and cleaning products. Not stocked: branded merchandise, personal stationery and anything that needs a purchase order over 100 pounds.

The cupboard is not a personal supply. Taking a ream of paper home is a small thing that adds up, and it is noticed.

The printer paper is for the office laser, not the label printer. Label stock is ordered separately and kept in the office cupboard, not the warehouse, because it walks.

The kitchen is shared and self-cleaning. Wash your mug, wipe the counter, and put your food in the fridge with your name and the date. Anything unlabelled and older than Friday is binned on Friday afternoon.

The dishwasher is loaded and started by the last person in the kitchen at the end of the day. Nobody's mother works here.

Milk and coffee are on a rota. The rota is on the fridge, and if you drink the last of the milk you write it on the list.

Cleaning products are kept under the sink, not in the kitchen cupboards next to food.""",
    ),
    (
        80,
        "Customer enquiry intake: what to capture",
        """Every enquiry, whether by phone, email, web form or at the counter, is captured on the same five fields before anything else happens. Without them, the enquiry cannot be routed or answered.

The five fields are: who is asking (name, company if any, contact number), what it is about (consignment number or a description), what they want (deliver, collect, quote, complain, return), when they need it, and who has taken ownership.

Add the channel and the time. A web enquiry at 9pm is answered the next morning; a phone call at 9pm goes to voicemail and is answered first thing. The time tells the next person what the customer has already waited.

If the customer does not know the consignment number, search by postcode and surname before asking them to find it. Most people ringing about a parcel do not have the number to hand, and making them hunt for it while you wait is a bad start.

Do not promise an outcome in the intake. Promise a response by a time, and name the person who will respond. "I will come back to you by 4pm today" is a commitment; "someone will look into it" is not.

The enquiry is logged even if it is resolved in the same call, with a one-line resolution. The log is the only way we learn what customers actually ask about.

Enquiries that need another team are handed over with the log reference, not forwarded as a raw email.""",
    ),
    (
        81,
        "Quote requests and new customer enquiries",
        """A quote request is a sales conversation, but it starts with operational facts. Do not quote until you know what is being moved, from where, to where, how big and how soon.

Ask: collection address and whether it is a business or a home, delivery address and postcode, number of parcels or items, dimensions and weight, whether it is fragile, perishable or high value, the collection window, the delivery window, and whether they need a signature or can accept a safe place.

Check the postcode against the route map. A postcode that looks close on the map can be a 25-minute detour, and a quote built on a straight-line distance will lose money.

For regular volume, take the details and pass them to the operations lead rather than quoting on the spot. Account rates are set by the operations lead, and a dispatcher who guesses will either lose the customer or lose money.

For one-off jobs, use the rate card and add the surcharges that apply. Say what is included and what is not, especially waiting time, redelivery and any congestion charge.

Send the quote in writing the same day, valid for 14 days, with the assumptions listed. If the customer's description was vague, say so in the assumptions.

Follow up once, after three working days. If there is no reply, leave it. Chasing twice looks desperate and wastes time.

Log the quote and the outcome so we can see what we win and what we lose.""",
    ),
    (
        82,
        "Account customers versus ad hoc bookings",
        """Account customers have a contract, a rate card, a named contact and a monthly invoice. Ad hoc customers book job by job and pay per job. The difference matters because the rules, the priorities and the paperwork are different.

Account customers get priority in the route plan where their contract says so, usually a before-noon or timed service. They also get a named account contact in the depot, who is the operations lead unless the contract says otherwise.

Ad hoc customers are fitted around the account work. They are not promised a time unless they pay for a timed service. Be honest about this at booking: "we can collect tomorrow, delivery within two working days" is better than an optimistic promise.

Account customers are invoiced monthly, with a breakdown by consignment. Ad hoc customers pay on collection or on delivery, depending on the booking. Do not extend credit to an ad hoc customer without the operations lead's approval.

Account queries go to the operations lead; ad hoc queries go to the dispatcher. Both are logged the same way.

Account customers sometimes ask for a favour outside the contract, such as a Saturday run at weekday rates. The answer is "I will ask the operations lead", not "yes" and not "no".

Ad hoc customers who book regularly, more than roughly twice a week for a month, are referred to the operations lead for an account conversation.

Never discuss one customer's rates with another.""",
    ),
    (
        83,
        "Service levels and daily cut-off times",
        """The standard service is next working day for bookings confirmed before 4pm. Bookings after 4pm go the day after next, unless a premium service is booked.

Cut-offs by depot: Leeds 4pm for next day, Hull 3:30pm because the trunk leaves earlier, York 3:30pm for the same reason. A booking taken after cut-off is not "squeezed in" without the dispatcher's agreement and a note on the record.

Collection cut-off is 3pm for same-day collection in the same city, and 11am for collection in a different city. After that, the collection is booked for the next day.

Timed services: before 10am and before noon are available in Leeds and York, and before noon only in Hull. They carry a surcharge and are capped per route, because a route can only carry so many timed stops before the rest are late.

The service level is measured on the delivery day, not the delivery time, unless a timed service was bought. A next-day parcel delivered at 6pm is on time. A before-noon parcel delivered at 12:10 is late.

Late rates are reviewed weekly. Anything above 5 per cent late on a route is investigated; above 10 per cent is escalated to the operations lead.

Customers who consistently book after cut-off and expect next day are offered an account with an earlier cut-off, not a daily exception.

The cut-off times are printed on the counter and on the booking screen.""",
    ),
    (
        84,
        "Bank holidays and peak planning",
        """Bank holidays reduce the working days in a month and catch out customers who count calendar days rather than working days. The dispatcher publishes the affected dates a month ahead on the counter and in the customer email.

There is no delivery on bank holidays except pre-booked premium jobs, which are priced accordingly and staffed by volunteers on the rota. The depots are closed to callers.

The day before a bank holiday is treated as a Friday: heavier volume, earlier cut-offs, and no new bookings after 2pm unless the operations lead agrees. The day after is treated as a Monday, with a backlog from the closure.

Collections on the day before a bank holiday must be on the trunk by 2pm, or they sit until the next working day. The trunk times are brought forward and the warehouse team is told at the morning briefing.

Customers are told at booking if their delivery falls across a bank holiday. "Booked today, delivered Thursday because of the bank holiday" prevents the "you promised next day" call.

The Christmas period is planned in October. The plan covers extra agency drivers, extended depot hours, a parcel cap per day, and a cut-off date for guaranteed pre-Christmas delivery.

Peak planning is led by the operations lead, with the administrator handling rota and the warehouse operative handling space. The plan is reviewed weekly from November.

No annual leave is approved in the peak week except in exceptional circumstances.""",
    ),
    (
        85,
        "Christmas peak: staffing and volume",
        """The Christmas peak runs from the last week of November to Christmas Eve, with the heaviest ten days in the middle. Volume roughly doubles, and the depot does not double in size, so the plan is about flow, not heroics.

Agency drivers are booked by mid-November for the whole peak, with a two-day induction before their first route. They are paired with a regular driver for the first day and given the simpler routes. They do not get high-value or cash-on-delivery work.

Warehouse cover is extended by two hours at each end of the day, and a Saturday shift runs through December. Overtime is offered by rota and confirmed in writing.

A daily parcel cap is set per depot, based on the vans, the cages and the bay space. Once the cap is reached, new bookings go to the next day, and the counter says so politely. Taking more than we can move is how parcels get lost in a cage for a week.

The dispatch desk runs an extra person from 2pm to 6pm to handle customer calls and redeliveries.

Parking and loading at the depots is tighter with the extra vans. The yard plan is redrawn in November and briefed to everyone.

The peak debrief happens in the second week of January, with numbers on volume, late rate, damage and agency performance. The findings feed the next year's plan.

Nobody is expected to skip breaks in December. Tired drivers cause the accidents that ruin the week.

Space is the constraint nobody plans for. Cages are ordered in October, the overspill area behind the loading bay is cleared and racked, and the quarantine shelf is emptied weekly instead of monthly so it does not become a graveyard. Each depot sets a maximum number of cages it can hold and a trigger point at 80 per cent, at which the operations lead starts diverting freight to another depot or holding collections.

The returns process is tightened in December too. Parcels that cannot be delivered are returned within three days rather than seven, because the shipper needs them back to resell before Christmas. The returns shelf is cleared every evening, not every Friday.

Customer communication steps up: a weekly email to account customers with cut-off dates, a notice on the website, and a recorded message on the depot phone after 6pm. The message says the last guaranteed delivery date and the depot opening hours over the holiday. It is recorded once, by the operations lead, and updated if anything changes.""",
    ),
    (
        86,
        "Van selection, weight and dimension limits",
        """We run a mix of small and medium panel vans, and one larger van with a tail lift at Leeds. Choosing the right van is part of the job, not an afterthought.

The payload plate is inside the driver's door. A medium van typically carries around 1,200kg and a small van around 800kg, but the plate is the authority. Never load to the roof and assume it is fine; volume fills before weight in a parcel operation, and an overloaded van is illegal and dangerous.

Dimensions matter as much as weight. The rear door height and width are on the plate. A parcel that does not fit through the door does not go on the van, even if it fits in the space inside.

The tail lift van is booked for pallets and heavy items. It is not a general-purpose van, because if it is out on a parcel route it is not available for the pallet job that pays for it.

Height restrictions: the Hull bay is 3.2 metres, and the York gate is 2.9 metres. A van with a roof rack or a ladder may not fit. Check before you drive in, not after.

If a load is over the payload or will not fit, tell the dispatcher before departure. The answer is a second run, a different van or fewer stops, not "we will manage".

The van allocation for the next day is on the whiteboard by 5pm. Drivers check it before loading, not after.""",
    ),
    (
        87,
        "Two-person deliveries: when and how",
        """Two-person deliveries are for items that cannot be handled safely by one person, or where the customer's premises require it. They are booked as such, and the second person is named on the manifest.

Triggers: any single item over 50kg, any pallet over 250kg, items longer than two metres, high-value items over 1,000 pounds, deliveries to a location with stairs and no lift, and any customer who has requested help.

The second person can be another driver, a warehouse operative or the dispatcher, but not a customer and not a passer-by. If no second person is available, the delivery is rebooked, not attempted alone.

At the door, the lead driver speaks to the customer and the second person handles the load. Both stay in view of each other. Do not carry a heavy item up stairs facing backwards; one person goes first and guides.

The customer is asked where they want the item placed, and told if it cannot go beyond the door for insurance reasons. Most damage claims come from moving furniture that we were not insured to move.

Both people sign the delivery sheet, and the POD notes "two-person delivery" with both names.

Two-person jobs are planned with time in the route, not squeezed into a normal stop. A two-person delivery takes 20 to 30 minutes, not five.

If the second person does not turn up, the lead driver rings the dispatcher before leaving the depot. Do not improvise.""",
    ),
    (
        88,
        "Address queries and postcode checks",
        """Most "wrong address" problems are visible before the van leaves. The dispatcher checks the postcode against the street name at booking, and the warehouse checks it again at put-away if the label looks odd.

A postcode covers a street or part of one, not a single house. If the postcode and the street do not match, the address is queried with the shipper before dispatch. Do not send a driver to find out.

Common problems: a flat number missing, a business name without a street number, a new-build address that is not in the mapping data, and a house name with no number. Each is a phone call to the shipper, not a guess.

If the shipper cannot be reached, the parcel is held and the customer is called. If the customer confirms the address, note who confirmed it and the time.

New-build addresses often fail the handheld's map. The driver uses the postcode and the street, and rings the customer if the door numbers are not yet fixed. Do not leave a parcel at a building site.

Rural addresses need a house name, a road name and a postcode, plus a landmark if the customer offers one. "The white house after the ford" is useful; "somewhere on the lane" is not.

Address changes after dispatch are chargeable and must be authorised by the shipper, not just the customer. A change of address can also change the route and the price.

The address check is recorded on the consignment notes.""",
    ),
    (
        89,
        "What3words and rural deliveries",
        """What3words is useful for rural stops, farm entrances, new estates and anywhere the postcode lands on a field. It is not a replacement for an address, and we only use it when the customer offers it or the driver asks for it.

Ask the customer to send the three words by text, not to read them over the phone. Words that sound alike are the main source of errors, and a text is checkable.

Enter the words into the app before leaving the previous stop, not while driving. If the app is offline, the words are no use; ask for a landmark and a phone number instead.

The three words identify a three-metre square, which may be a gate, a yard or the middle of a field. The driver still needs to find the entrance and the door. Do not drive across a field or up a private track without the customer's clear instruction.

Rural deliveries in the East Riding and around York often have long tracks, cattle grids and no mobile signal. The driver rings the customer before the last 10 minutes of the journey if signal allows, and agrees where to meet if the track is unsuitable.

If the customer cannot be reached and the location is not safe or obvious, the parcel is carded at the nearest safe point and the customer is called from the depot.

What3words is recorded in the delivery notes, not used as the primary address. The postcode remains the address of record.

Drivers do not share a customer's three words outside the job.""",
    ),
    (
        90,
        "Schools, hospitals and care settings",
        """Schools, hospitals, care homes and nurseries have controlled access, and the rules are stricter than a normal business. Always go to reception first, and never wander to find a department.

Schools: deliveries are accepted at the main office during term time, usually before 3pm. Do not deliver during the school run, and do not park on the zig-zags. During holidays, the site may be closed or have a caretaker only; ring ahead if the consignment is large.

Hospitals: go to the main reception or the goods entrance, not the ward. Security will direct you and may issue a pass. Do not use clinical bins, do not block an ambulance bay, and do not take a trolley through a ward corridor without permission.

Care homes: ring the bell and wait. Do not enter a resident's room. Deliveries for a named resident are handed to staff, who sign. If the item is personal and the resident wants it in their room, staff decide, not the driver.

Nurseries: hand to staff at the door, never to a child. Do not enter the play area.

In all these settings, the signature is from a staff member with a name and a role, and the POD notes the role, for example "reception, Leeds General".

If access is refused, the parcel returns to the depot and the customer is called. Do not leave it at a gate or in a porch.

Safeguarding: if you see something that concerns you, report it to the operations lead, who will decide whether to escalate. Do not discuss it with the customer.""",
    ),
    (
        91,
        "Flats, apartments and communal entrances",
        """Flats are where deliveries go to die. The intercom does not work, the communal door is locked, and the flat number is missing from the label. A few habits make the difference.

Before leaving the van, check the flat number on the manifest. If it is missing, ring the customer from the van. If there is no answer, try the intercom for the building and the concierge if there is one.

If the intercom works, ring the flat and wait. Do not press every button. If the door is open, go to the flat and knock; do not leave the parcel in the lobby unless the customer has agreed.

If the lobby is secure and the customer has agreed to a safe place, leave the parcel in the lobby and photograph it. If the lobby is open to the street, it is not a safe place.

For high-rise blocks, use the lift for heavy items and the stairs for light ones if the lift is slow. Do not prop the communal door open with a parcel.

If the customer is not in and there is a concierge, ask whether they will take it. A concierge signature is acceptable if they agree and the POD notes "concierge".

If there is no access and no answer, card the parcel and photograph the entrance, including the building number. Note the time and the fact that the intercom was tried.

Flats with a broken entry system are a common complaint. Report the building to the dispatcher so the next driver knows.""",
    ),
    (
        92,
        "Neighbour deliveries",
        """Leaving a parcel with a neighbour is a favour, not a right. It needs the neighbour's agreement at the time and, ideally, the customer's agreement in advance.

If the customer has nominated a neighbour in the delivery notes, deliver there, note the house number and get the neighbour's signature. The neighbour can refuse, and that is fine.

If there is no nomination, the driver may ask a neighbour only if the parcel is not high value, not perishable, not age-restricted, and the neighbour is clearly at home and willing. The driver notes the house number and the neighbour's name.

Never leave a parcel with a neighbour who is not at home, or with a neighbour who seems unsure. "I suppose so" is not agreement.

Never leave a parcel with a neighbour in a block of flats where the neighbour cannot be identified, or in a shared house where the parcel could be taken by anyone.

The card through the customer's door must say where the parcel is, with the house number, and the time. Without the card, the customer has no idea.

The POD notes "left with neighbour at 14" and the neighbour's signature. If the neighbour signs with an illegible mark, print their name.

If the customer later says they did not authorise it, the parcel is recovered from the neighbour by the driver on the next route, and the complaint is logged. Do not argue with the customer about it.

Repeated neighbour deliveries on one route suggest the route timing is wrong.""",
    ),
    (
        93,
        "Refused deliveries",
        """A refusal is a decision by the customer not to accept the parcel. It is recorded as a refusal, not as a failed attempt, because the paperwork, the charge and the return are different.

Ask why, and write the reason in the customer's words if it is short. Common reasons: damaged packaging, wrong item, no longer wanted, ordered by mistake, too late, or the customer is refusing to pay a charge.

If the refusal is about damage, photograph the packaging before taking it back. If it is about a charge, do not argue; take the parcel back and let the dispatcher resolve it.

Get the customer's name and, if they will give it, a signature on the refusal note. If they will not sign, note "refused, no signature" and the time.

The parcel goes back to the depot, is scanned as refused, and is quarantined if damaged. The shipper is notified the same day, because a refusal often means the shipper needs to contact the customer.

A refusal is not a return to sender until the shipper confirms. The parcel is held for five working days.

If a customer refuses a parcel and then rings the depot asking for it, the dispatcher can arrange redelivery if the parcel is still there. Do not promise it before checking.

Refusals are reviewed weekly. A spike on one route or one shipper is worth investigating.

Never leave a refused parcel on the doorstep "for the customer to decide".""",
    ),
    (
        94,
        "Photo evidence: what to take and what not to",
        """Photos support the scan, they do not replace it. A photo without a scan is not a POD, and a scan without a photo is acceptable only where the customer has signed.

Take a photo when: a parcel is left in a safe place, left with a neighbour, carded, damaged, refused, or delivered to a communal area. Also photograph a damaged parcel at the point of discovery and a defect on a van.

The photo should show the parcel and enough of the location to identify it: the door, the door number, the porch, the reception desk. A close-up of a label proves nothing about where it was left.

Do not photograph customers' faces, children, interiors, paperwork with personal data, or anything that would embarrass them. If a customer is in the frame, ask them to step aside or take the photo from an angle that excludes them.

Do not post delivery photos in group chats, on social media or in personal messages. They are uploaded to the system and nowhere else.

Photos are stored against the consignment for 90 days, then deleted unless there is an open claim. Do not keep copies on a personal phone.

If a customer objects to a photo, explain that it is for their protection and ours. If they still object, do not take it; note the objection and get a signature instead.

A photo that shows a parcel on a doorstep in the rain is evidence of a bad delivery, not a good one.""",
    ),
    (
        95,
        "Absence reporting and no-shows",
        """If you cannot come to work, ring the depot before 6am for an early shift and at least two hours before a late shift. A text is not enough unless the operations lead has agreed to it.

Give your name, your route or role, the reason in brief, and when you expect to be back. You do not have to give medical detail to the dispatcher; "unwell" is enough, and any detail goes to the operations lead.

The dispatcher records the absence on the rota and starts cover: the other driver at the depot, then an agency driver, then a reduced route. The earlier the call, the better the cover.

If you do not ring and do not arrive, the dispatcher rings you at 15 minutes past your start time, then your emergency contact at 30 minutes, then the operations lead. A no-show is treated as a welfare concern first and a disciplinary matter second.

Returning to work after sickness: a self-certification for up to seven days, a doctor's note beyond that. The operations lead may ask for a phased return after a long absence.

Repeated short absences, such as every Monday, are handled by the operations lead with a welfare conversation, not a public telling-off.

Holiday is booked in advance and is not absence. Do not ring in sick for a day you wanted off and were refused.

Absence records are confidential and kept by the administrator.""",
    ),
    (
        96,
        "Internal comms: noticeboard and briefings",
        """The noticeboard by the office door is the official channel for rota changes, safety notices and depot announcements. If it is not on the board, it is not official.

The administrator updates the board every Monday and whenever something urgent changes. Items are dated and initialled, and old items are removed, not left to yellow.

The morning briefing at 6:15am is five minutes, standing up, at the dispatch desk. It covers: routes and any changes, vans out of service, volume warnings, safety reminders, and one thing that went well yesterday. It is not a meeting and it does not run over.

Drivers who are already out get the briefing by radio at 6:30am, in the same five-minute format. Do not read out a long list; give the changes and the safety item.

The group chat is for quick questions and shift cover, not for announcements, complaints or anything about a customer. Anything with a customer name or address is a phone call.

Bad news is shared by the operations lead, not leaked in the chat. If a route is cancelled or a customer is angry, the team hears it from the lead with the facts.

Suggestions go in the box by the kitchen door or to the operations lead directly. Every suggestion gets an answer, even if the answer is no.

The noticeboard is photographed at the end of each week and filed, so there is a record of what was communicated.""",
    ),
    (
        97,
        "Customer feedback, reviews and surveys",
        """Feedback arrives by phone, email, the website and occasionally in person. All of it is logged, including the good, because a file full of complaints and no praise is not a true picture.

A compliment about a named driver is passed to the driver the same week, and copied to the operations lead. It goes on the noticeboard if the driver agrees.

A complaint follows the escalation ladder. It is not answered on a review site, and it is not argued with in public. The operations lead decides whether a public reply is appropriate, and the reply is short, factual and invites the customer to contact us directly.

Reviews are checked weekly by the administrator. A review that names a driver or a customer is screenshot and sent to the operations lead, then left alone.

The quarterly survey goes to account customers only, five questions, no more. Results are reviewed by the operations lead and the director, and one improvement is chosen for the next quarter.

Feedback themes are reviewed monthly: late deliveries, damage, communication, driver conduct. The top theme gets an action, an owner and a date.

Do not offer a voucher or a refund in exchange for a review. Do not ask staff to leave reviews.

Feedback about a third-party carrier is passed to the carrier's account manager, with the consignment details.""",
    ),
    (
        98,
        "Driver wellbeing: heat, cold and long days",
        """The job is physical, the van is not always comfortable, and the weather does most of the damage. Looking after yourself is part of the job, not an extra.

In hot weather, carry water and drink it. The van cab can reach 40 degrees in direct sun, so park in shade where you can and open the windows before loading. Do not leave anyone, including a pet, in a parked van. Take breaks in the shade, not in the cab with the engine running.

In cold weather, wear layers and keep a spare pair of gloves and socks in the van. Wet feet make a long day miserable and a cold day dangerous. The depot keeps spare gloves and hand warmers in winter.

Sun cream is provided in summer. So is water. If either runs out, tell the administrator, not the group chat.

Long days: if a route is running more than two hours beyond the plan, ring the dispatcher and agree what to drop. Do not skip lunch and do not skip the toilet. A driver who is dehydrated and rushed makes mistakes.

Mental load: a bad customer, a complaint or a near-miss can sit with you all day. Tell the operations lead, who can arrange a debrief or adjust the route. The conversation is confidential.

The depot has a quiet room, which is the small office by the counter. Use it if you need ten minutes.

If a colleague seems not themselves, ask them. If you are worried, tell the operations lead. That is not grassing; it is looking out for someone.""",
    ),
    (
        99,
        "Agency drivers and hired vehicles",
        """Agency drivers cover sickness, holiday and peak. They are competent drivers, but they do not know our routes, our customers or our paperwork, so the first day is always supervised.

Before an agency driver starts: the operations lead checks the licence, the right to work and the insurance position. The agency confirms the driver is covered for our vehicles. No confirmation, no keys.

The first day is a shadow with a regular driver on the same route. The second day is a solo route with a simple postcode set and a named contact at the depot. High-value, cash-on-delivery and pallet work come later, if at all.

Agency drivers get a one-page brief: depot times, the phone number, the scan rules, the safe place rules and what to do if a parcel is damaged. They sign to say they have read it.

Hired vehicles are checked before use, photographed, and returned with the same fuel level. Any damage found at collection is photographed and reported before the van leaves the hire yard, or we pay for it.

Hired vans are not branded, so the driver carries ID and a letter of authority on company paper. Customers are told in advance if a plain van is coming.

Agency hours are recorded separately and checked against the agency invoice. Discrepancies go to the operations lead, not to the driver.

An agency driver who does not follow the scan or safe place rules is not booked again, and the agency is told why.""",
    ),
    (
        100,
        "Depot maintenance and reporting faults",
        """The depot is a working building and things break. A fault reported early is a repair; a fault ignored is an accident or a closure.

Report immediately: anything electrical that sparks or smells, a leak, a broken roller shutter, a damaged loading bay edge, a fire door that will not close, a broken light in the warehouse, or a trip hazard on the yard.

Report within the week: a dripping tap, a sticking door, a broken chair, a flickering light, a pothole in the yard, a damaged cage.

The fault log is in the office, with columns for date, location, description, who reported it and the action taken. The administrator reviews it every Monday and chases anything open for more than two weeks.

Contractors are booked by the administrator with the operations lead's approval. They sign in, are escorted in the warehouse, and do not work alone near the loading bay.

Do not attempt electrical or gas repairs yourself, and do not "make safe" with tape and a chair. Isolate the area and report it.

The yard is checked monthly for potholes, drainage and lighting. The roller shutter is serviced twice a year, and the tail lifts annually.

A fault that affects safety closes the area, not the whole depot. The operations lead decides, and the decision is written on the fault log.

Photos of the fault help the contractor and the landlord. Take one before you report it.""",
    ),
)
