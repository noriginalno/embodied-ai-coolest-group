from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent

cases = []
source_edges = []
target_edges = []
mappings = []
edge_tests = []


def add_case(cid, name, expression, context, source_domain, target_domain, case_type,
             snodes, sedges, tnodes, tedges, maps, tests, provenance):
    cases.append({
        'case_id': cid, 'case_name': name, 'expression': expression, 'context': context,
        'source_domain': source_domain, 'target_domain': target_domain,
        'case_type': case_type, 'qualitative_note': provenance
    })
    for node_id, label, node_type in snodes:
        source_edges.append({'case_id':cid,'node_id':node_id,'label':label,'node_type':node_type})
    for i, e in enumerate(sedges,1):
        edge_id=f'{cid}_S{i:02d}'
        source_edges.append({'case_id':cid,'edge_id':edge_id,'source_node':e[0],'relation':e[1],
                             'target_node':e[2],'scope':'selected','evidence':e[3], 'provenance':provenance})
    for node_id, label, node_type in tnodes:
        target_edges.append({'case_id':cid,'node_id':node_id,'label':label,'node_type':node_type})
    for i, e in enumerate(tedges,1):
        edge_id=f'{cid}_T{i:02d}'
        target_edges.append({'case_id':cid,'edge_id':edge_id,'source_node':e[0],'relation':e[1],
                             'target_node':e[2],'scope':'in_scope','evidence':e[3], 'provenance':provenance})
    for m in maps:
        mappings.append({'case_id':cid,'source_node':m[0],'target_node':m[1], 'rationale':m[2], 'confidence':m[3], 'context_span':context, 'annotator':'assistant-prepared draft; team validation pending', 'source':provenance, 'decision_note':m[2]})
    for t in tests:
        edge_tests.append({'case_id':cid,'source_edge_id':f'{cid}_S{t[0]:02d}',
                           'target_edge_id':f'{cid}_T{t[1]:02d}' if t[1] else '',
                           'status':t[2], 'rationale':t[3]})

# 1. PATH -> CAREER, turning point (slide 34)
add_case('C01','Career turning point','She is at a turning point in her career.',
 'She is making a consequential career decision that redirects her professional trajectory.',
 'PATH / JOURNEY','CAREER DEVELOPMENT','good_fit',
 [('traveller','traveller','agent'),('route','route','trajectory'),('goal','destination','endpoint'),('turn','turning point','decision_point'),('milestone','milestone','progress_marker')],
 [('traveller','traverses','route','A traveller moves along a route.'),('route','leads_to','goal','A route is directed toward a destination.'),('traveller','reaches','turn','The traveller reaches a decision point.'),('turn','redirects','route','A turning point changes the route direction.')],
 [('person','person','agent'),('career','career trajectory','trajectory'),('goal','career goal','endpoint'),('decision','major career decision','decision_point'),('mentor','mentor','supporter')],
 [('person','progresses_through','career','A person advances through a career.'),('career','orients_toward','goal','Career development is goal-directed.'),('person','faces','decision','The person faces a career decision.'),('decision','redirects','career','The decision changes the career direction.'),('mentor','supports','person','A mentor may support career development.')],
 [('traveller','person','Both occupy the agent role.',3),('route','career','Both represent an ordered trajectory.',3),('goal','goal','Both are desired endpoints.',3),('turn','decision','Both mark a consequential change in direction.',3)],
 [(1,1,'preserved','Traversing a route corresponds to progressing through a career.'),(2,2,'preserved','A destination corresponds to a career goal.'),(3,3,'preserved','Reaching a turning point corresponds to facing a major decision.'),(4,4,'preserved','Both relations redirect the ongoing trajectory.')],
 'Class 05 slide 34; slide 7; team file “Два графа.pdf”, pp. 1–2 (career context).')

# 2. PATH -> CAREER, right track (slide 7)
add_case('C02','On the right track','She is on the right track for promotion.',
 'Her current work is appropriate progress toward a promotion.',
 'PATH / JOURNEY','CAREER DEVELOPMENT','good_fit',
 [('traveller','traveller','agent'),('origin','starting point','origin'),('route','route','trajectory'),('goal','destination','endpoint'),('marker','milestone','progress_marker'),('obstacle','obstacle','impediment')],
 [('traveller','starts_at','origin','A journey begins at a starting point.'),('traveller','traverses','route','A traveller follows a route.'),('route','leads_to','goal','The route leads to a destination.'),('marker','marks_progress_on','route','A milestone marks progress.'),('obstacle','blocks','route','An obstacle blocks movement.')],
 [('person','employee','agent'),('entry','current role','origin'),('career','career trajectory','trajectory'),('goal','promotion','endpoint'),('certificate','qualification','progress_marker'),('setback','setback','impediment')],
 [('person','begins_at','entry','The employee starts in a role.'),('person','progresses_through','career','The employee advances along a career.'),('career','leads_to','goal','The trajectory may lead to promotion.'),('certificate','marks_progress_on','career','A qualification marks advancement.'),('setback','hinders','career','A setback can hinder advancement.')],
 [('traveller','person','Both are the agent advancing.',3),('origin','entry','Both are starting positions.',3),('route','career','Both are ordered trajectories.',3),('goal','goal','Both are endpoints.',3),('marker','certificate','Both mark progress.',2),('obstacle','setback','Both impede progress.',3)],
 [(1,1,'preserved','Starting a journey corresponds to entering a career role.'),(2,2,'preserved','Traversing a route corresponds to career progression.'),(3,3,'preserved','A destination corresponds to promotion.'),(4,4,'preserved','A milestone corresponds to a qualification marking progress.'),(5,5,'preserved','An obstacle corresponds to a career setback.')],
 'Class 05 slide 7; team file “Два графа.pdf”, p. 1 (career graph).')

# 3. PATH -> CAREER, roadblock (slide 31)
add_case('C03','Career roadblock','The plan has hit a roadblock.',
 'A planned career or project goal cannot currently be reached because progress is blocked.',
 'PATH / JOURNEY','CAREER / PROJECT PROGRESS','good_fit',
 [('agent','traveller','agent'),('route','route','trajectory'),('goal','goal','endpoint'),('obstacle','roadblock','impediment'),('subgoal','subgoal','milestone')],
 [('agent','traverses','route','An agent follows a route.'),('route','leads_to','goal','A route leads to a goal.'),('obstacle','blocks','route','A roadblock prevents movement.'),('agent','pursues','subgoal','The traveller pursues an intermediate goal.')],
 [('person','planner','agent'),('plan','plan trajectory','trajectory'),('outcome','project goal','endpoint'),('blocker','constraint','impediment'),('task','subgoal','milestone'),('team','team','supporter')],
 [('person','executes','plan','A planner follows a plan.'),('plan','aims_at','outcome','The plan is goal-directed.'),('blocker','prevents_progress_on','plan','A constraint blocks progress.'),('person','works_toward','task','The person pursues a subgoal.'),('team','supports','person','A team may provide support.')],
 [('agent','person','Both are agents acting toward a goal.',3),('route','plan','Both organize ordered progress.',3),('goal','outcome','Both are endpoints.',3),('obstacle','blocker','Both prevent progress.',3),('subgoal','task','Both are intermediate objectives.',2)],
 [(1,1,'preserved','Traversing a route maps to executing a plan.'),(2,2,'preserved','The route endpoint maps to the planned outcome.'),(3,3,'preserved','A roadblock maps to a constraint preventing progress.'),(4,4,'preserved','An intermediate goal maps to a task.')],
 'Class 05 slide 31 (roadblock example); relation pattern follows slides 10–14.')

# 4. PATH -> CAREER, crossroads
add_case('C04','Career crossroads','At a crossroads, she had to choose her next career move.',
 'The person must choose between alternative professional directions.',
 'PATH / JOURNEY','CAREER DECISION','good_fit',
 [('traveller','traveller','agent'),('fork','fork / crossroads','junction'),('route_a','route A','alternative_path'),('route_b','route B','alternative_path'),('destination','destination','endpoint')],
 [('traveller','approaches','fork','A traveller reaches a junction.'),('fork','offers','route_a','A fork offers one route.'),('fork','offers','route_b','A fork offers another route.'),('traveller','chooses','route_a','A traveller chooses a route.')],
 [('person','employee','agent'),('decision','career decision','junction'),('option_a','management track','alternative'),('option_b','research track','alternative'),('goal','career goal','endpoint')],
 [('person','faces','decision','An employee faces a decision.'),('decision','offers','option_a','The decision has a management option.'),('decision','offers','option_b','The decision has a research option.'),('person','chooses','option_a','The employee selects one direction.'),('option_a','can_lead_to','goal','A career option may lead to a goal.')],
 [('traveller','person','Both are decision-making agents.',3),('fork','decision','Both are choice points between branches.',3),('route_a','option_a','Both are alternative directions.',3),('route_b','option_b','Both are alternative directions.',3),('destination','goal','Both are desired endpoints.',2)],
 [(1,1,'preserved','Reaching a fork maps to facing a career decision.'),(2,2,'preserved','A branch maps to one available career option.'),(3,3,'preserved','The second branch maps to the alternative career option.'),(4,4,'preserved','Choosing a route maps to choosing a career direction.')],
 'Class 05 slide 7 (“at a crossroads” → a major decision); exit-ticket fork extension.')

# 5. PATH -> RECOVERY, difficult stretch (team file)
add_case('C05','Recovery as a journey','This is a difficult stretch on the road to recovery.',
 'After a hand injury, rehabilitation is temporarily slowed, but the person still aims to play the violin again.',
 'PATH / JOURNEY','REHABILITATION','good_fit',
 [('traveller','traveller','agent'),('route','route','trajectory'),('destination','destination','endpoint'),('obstacle','obstacle','impediment'),('companion','companion','supporter')],
 [('traveller','traverses','route','A traveller progresses along a route.'),('route','leads_to','destination','The route leads to a destination.'),('obstacle','slows','route','An obstacle slows movement.'),('companion','travels_with','traveller','A companion accompanies the traveller.')],
 [('irina','Irina / patient','agent'),('rehab','rehabilitation stages','trajectory'),('violin','playing the violin again','endpoint'),('pain','increased pain','impediment'),('therapist','rehabilitation support','supporter')],
 [('irina','progresses_through','rehab','Irina goes through rehabilitation.'),('rehab','aims_at','violin','Rehabilitation aims to return to playing.'),('pain','slows','rehab','Increased pain slows rehabilitation.'),('therapist','accompanies','irina','A therapist accompanies the patient.'),('therapist','supports','rehab','A therapist supports rehabilitation.')],
 [('traveller','irina','Both are the person undertaking the journey/process.',3),('route','rehab','Both are ordered processes.',3),('destination','violin','Both are the intended endpoint.',3),('obstacle','pain','Both impede progress.',3),('companion','therapist','A therapist can accompany the patient, though the role is not identical.',2)],
 [(1,1,'preserved','Travelling a route maps to progressing through rehabilitation.'),(2,2,'preserved','The destination maps to the goal of playing again.'),(3,3,'preserved','An obstacle slowing the route maps to pain slowing rehabilitation.'),(4,4,'preserved','A companion maps to a person accompanying the patient.')],
 'Team file “Два графа.pdf”, pp. 1–2 (recovery example); companion mapping is an explicit modelling extension.')

# 6. PATH -> RECOVERY, stopover / interruption
add_case('C06','Recovery pause','Pain forced her to pause rehabilitation before continuing toward her goal.',
 'The rehabilitation process contains a temporary interruption rather than a permanent change of destination.',
 'PATH / JOURNEY','REHABILITATION','good_fit',
 [('traveller','traveller','agent'),('route','route','trajectory'),('stopover','stopover / intermediate stop','temporary_pause'),('obstacle','obstacle','impediment'),('destination','destination','endpoint')],
 [('traveller','traverses','route','A traveller follows a route.'),('traveller','pauses_at','stopover','A traveller pauses at an intermediate stop.'),('traveller','resumes_from','stopover','A traveller resumes after the stop.'),('obstacle','delays','route','An obstacle delays progress.'),('route','leads_to','destination','The route still leads to the destination.')],
 [('patient','patient','agent'),('rehab','rehabilitation','trajectory'),('break','temporary break in sessions','temporary_pause'),('pain','pain flare','impediment'),('goal','return to violin','endpoint'),('clinician','clinician','supporter')],
 [('patient','continues','rehab','The patient continues rehabilitation.'),('patient','pauses_during','break','Sessions are temporarily interrupted.'),('patient','resumes_after','break','The patient resumes after the interruption.'),('pain','delays','rehab','Pain delays progress.'),('rehab','aims_at','goal','Rehabilitation still aims at the same goal.'),('clinician','supports','patient','Clinical support remains available.')],
 [('traveller','patient','Both are agents undergoing a process.',3),('route','rehab','Both are an ordered course.',3),('stopover','break','Both are temporary pauses.',3),('obstacle','pain','Both delay progress.',3),('destination','goal','Both are intended endpoints.',3)],
 [(1,1,'preserved','Following a route maps to continuing rehabilitation.'),(2,2,'preserved','A stopover maps to a temporary break.'),(3,3,'preserved','Resuming from a stop maps to resuming sessions.'),(4,4,'preserved','An obstacle delaying movement maps to pain delaying rehabilitation.'),(5,5,'preserved','The destination remains the rehabilitation goal.')],
 'Team file “Два графа.pdf”, p. 1 (sessions interrupted by increased pain); stopover is modelled as a temporary intermediate pause.')

# 7. FORCE -> SOCIAL PRESSURE, pushed to change position
add_case('C07','Social pressure changes a position','The group pushed him to change his position.',
 'Other people exert social pressure that leads an individual to change a stated position.',
 'FORCE DYNAMICS','SOCIAL CONSTRAINT','good_fit',
 [('group','force source / group','agent'),('person','recipient','recipient'),('force','socially modelled force','force'),('resistance','resistance','counterforce'),('position','position','state')],
 [('group','exerts_force_on','person','A force source acts on a recipient.'),('force','changes_state_of','person','Force changes the recipient state.'),('resistance','opposes','force','Resistance counters applied force.'),('force','overcomes','resistance','A stronger force can overcome resistance.')],
 [('group','group','social agent'),('individual','individual','recipient'),('demand','social demand','constraint'),('stance','stated position','state'),('objection','objection','counterforce')],
 [('group','pressures','individual','The group applies social pressure.'),('demand','constrains','individual','A demand constrains the individual.'),('individual','changes','stance','The individual changes position.'),('objection','resists','demand','An objection resists a demand.')],
 [('group','group','Same acting social agent.',3),('person','individual','Same recipient role.',3),('force','demand','Both exert constraint.',2),('resistance','objection','Both oppose the applied force.',3),('position','stance','Both are states that can change.',3)],
 [(1,1,'preserved','Exerting force maps to applying social pressure.'),(2,3,'preserved','Changing the recipient state maps to changing a stated position.'),(3,4,'preserved','Resistance maps to objection.'),(4,4,'conflicted','The source relation says force overcomes resistance, while the target edge says the objection resists the demand. The direction of influence is reversed.')],
 'Class 05 slide 34 (force-dynamic example); slides 27–29 on context and force relations.')

# 8. FORCE -> SOCIAL PRESSURE, pressure to accept
add_case('C08','Pressure to accept an offer','She is under pressure to accept the offer.',
 'Social demands constrain her choice. The sentence does not describe measurable pressure in a physical system.',
 'FORCE / PHYSICAL PRESSURE','SOCIAL CONSTRAINT','context_shift_figurative',
 [('force_source','external force','agent'),('person','person under force','recipient'),('pressure','pressure','force'),('choice','available choice','state'),('resistance','resistance','counterforce')],
 [('force_source','exerts_pressure_on','person','External pressure acts on a person.'),('pressure','constrains','choice','Pressure narrows available choices.'),('person','resists','pressure','A person may resist pressure.'),('pressure','increases_cost_of','resistance','Resistance may become harder under pressure.')],
 [('society','social demands','agent'),('woman','woman','recipient'),('offer','offer decision','state'),('refusal','refusal option','alternative'),('expectation','social expectation','constraint')],
 [('society','pressures','woman','Social demands are directed at the woman.'),('expectation','constrains','offer','Expectations constrain the decision.'),('woman','may_reject','offer','The woman retains an alternative.'),('woman','resists','expectation','The woman can resist the expectation.')],
 [('force_source','society','Both supply external demands.',3),('person','woman','Both are the recipient.',3),('pressure','expectation','Both constrain choice.',2),('choice','offer','Both represent a decision.',2),('resistance','refusal','Both are ways of opposing pressure.',2)],
 [(1,1,'preserved','External force maps to social pressure.'),(2,2,'preserved','Constrained choice maps to an offer decision under expectation.'),(3,4,'preserved','Resistance maps to resisting the expectation.'),(4,3,'omitted','The source relation does not specify the target option itself.')],
 'Class 05 slide 27 (figurative pressure example); literal contrast is C13.')

# 9. CONTAINER -> BELONGING
add_case('C09','Inside the research community','She is inside the research community.',
 'Inside refers to membership and participation, not physical location inside a building.',
 'CONTAINER','BELONGING / EXCLUSION','good_fit',
 [('boundary','container boundary','boundary'),('interior','inside region','interior'),('person','entrant','agent'),('member','member','member'),('outsider','outsider','nonmember')],
 [('boundary','encloses','interior','A boundary separates inside from outside.'),('person','enters','interior','An entity can enter a container.'),('member','belongs_within','interior','Members are inside the container.'),('boundary','excludes','outsider','A boundary can exclude outsiders.')],
 [('community','research community','group'),('membership','membership boundary','boundary'),('researcher','researcher','agent'),('network','research network','interior'),('nonmember','non-member','nonmember')],
 [('membership','defines','network','Membership defines the relevant community.'),('researcher','joins','community','A researcher joins the group.'),('researcher','participates_in','network','A member participates in the network.'),('membership','excludes','nonmember','Non-members are outside the group.')],
 [('boundary','membership','Both define inclusion and exclusion.',3),('interior','network','Both are the included domain.',2),('person','researcher','Both are entrants/participants.',3),('member','researcher','Both have an included-member role.',3),('outsider','nonmember','Both are excluded from the group.',3)],
 [(1,1,'preserved','Container boundaries map to membership boundaries.'),(2,2,'preserved','Entering a container maps to joining the community.'),(3,3,'preserved','Being inside maps to participation as a member.'),(4,4,'preserved','Exclusion from a container maps to non-membership.')],
 'Class 05 slide 34 (CONTAINER → BELONGING / EXCLUSION).')

# 10. CLEANLINESS -> MORAL PURITY
add_case('C10','Cleared name','The investigation cleared her name.',
 'An investigation removes suspicion attached to a person’s reputation and restores a clean record.',
 'CLEANLINESS','MORAL PURITY / REPUTATION','good_fit',
 [('stain','stain','contaminant'),('surface','surface','surface'),('cleaner','cleaning agent','agent'),('cleaning','cleaning process','process'),('clean_surface','clean surface','result')],
 [('stain','marks','surface','A stain marks a surface.'),('stain','contaminates','surface','A stain contaminates a surface.'),('cleaner','removes','stain','Cleaning removes the stain.'),('cleaning','restores','clean_surface','Cleaning restores a clean state.')],
 [('accusation','accusation / suspicion','contaminant'),('reputation','reputation','surface'),('investigation','investigation','agent'),('inquiry','investigative process','process'),('record','cleared record','result'),('trust','public trust','extension'),('community','community','agent')],
 [('accusation','damages','reputation','An accusation damages reputation.'),('accusation','taints','reputation','Suspicion taints reputation.'),('investigation','removes','accusation','An investigation can remove suspicion.'),('inquiry','clears','record','An inquiry can clear a record.'),('community','may_restore','trust','The community may restore trust.')],
 [('stain','accusation','Both are sources of contamination/taint.',3),('surface','reputation','Both are affected states.',3),('cleaner','investigation','Both are agents/process initiators that remove contamination.',3),('cleaning','inquiry','Both are removal processes.',3),('clean_surface','record','Both are restored clean states.',3)],
 [(1,1,'preserved','A stain marking a surface maps to an accusation damaging reputation.'),(2,2,'preserved','Contamination maps to reputational taint.'),(3,3,'preserved','Removing a stain maps to removing suspicion.'),(4,4,'preserved','Restoring cleanliness maps to clearing a record.')],
 'Class 05 slide 34 (cleanliness → moral purity); slide 26 worked example.')

# 11. BALANCE -> JUSTICE
add_case('C11','Balance and fair decision','The judge weighed both sides before making a fair decision.',
 'Competing claims are considered under rules, and unequal consideration can create bias.',
 'BALANCE','JUSTICE / FAIR DECISION','good_fit',
 [('weights','weights','force_source'),('beam','beam','system'),('fulcrum','fulcrum','support'),('tilt','tilt','imbalance'),('equilibrium','equilibrium','balanced_state'),('unequal_weights','unequal weights','condition'),('equal_weights','equal weights','condition')],
 [('weights','exert_force_on','beam','Weights act on a beam.'),('fulcrum','supports','beam','A fulcrum supports the system.'),('unequal_weights','create','tilt','Unequal weights create a tilt.'),('equal_weights','produce','equilibrium','Equal weights produce equilibrium.')],
 [('claims','competing claims','force_source'),('decision','judicial decision','system'),('rules','legal rules','support'),('bias','bias','imbalance'),('fairness','fair treatment','balanced_state'),('unequal_consideration','unequal consideration','condition'),('equal_consideration','equal consideration','condition')],
 [('claims','influence','decision','Claims influence a decision.'),('rules','structure','decision','Rules structure judicial judgment.'),('unequal_consideration','creates','bias','Unequal consideration creates bias.'),('equal_consideration','supports','fairness','Fair consideration supports a fair outcome.')],
 [('weights','claims','Both exert influence on the decision system.',3),('beam','decision','Both are the system being acted upon.',2),('fulcrum','rules','Both support/structure the system.',3),('tilt','bias','Both indicate imbalance.',3),('equilibrium','fairness','Both are desired balanced states, with contextual limits.',2)],
 [(1,1,'preserved','Weights acting on a beam map to claims influencing a decision.'),(2,2,'preserved','A fulcrum supporting the beam maps to rules structuring judgment.'),(3,3,'preserved','A tilt maps to bias caused by unequal consideration.'),(4,4,'preserved','Equilibrium maps to fair treatment.')],
 'Class 05 slide 25 (BALANCE → JUSTICE worked example).')

# 12. BALANCE -> JUSTICE, tilted decision (additional figurative case)
add_case('C14','Decision tilted toward the wealthy','The decision was tilted in favor of the wealthy.',
 'The sentence criticizes a judgment that gives unequal weight to competing interests and favors one party.',
 'BALANCE','JUSTICE / BIAS','good_fit',
 [('load','unequal load','force_source'),('beam','beam','system'),('fulcrum','fulcrum','support'),('tilt','tilt','imbalance'),('level','level position','balanced_state'),('heavy_side','heavy side','directional_result')],
 [('load','exerts_force_on','beam','A load exerts force on a beam.'),('load','causes','tilt','Unequal loading causes a tilt.'),('fulcrum','supports','beam','A fulcrum supports the beam.'),('tilt','moves_toward','heavy_side','A tilted beam moves toward the heavier side.')],
 [('advantage','wealth advantage','force_source'),('judgment','judicial decision','system'),('rules','legal rules','support'),('bias','bias','imbalance'),('favor','favorable outcome for wealthy party','result'),('impartiality','impartial treatment','balanced_state')],
 [('advantage','influences','judgment','A wealth advantage influences the decision.'),('advantage','creates','bias','Unequal advantage can create bias.'),('rules','structure','judgment','Rules structure the decision.'),('bias','favors','favor','Bias favors one party.'),('impartiality','constrains','judgment','Impartiality is a condition for fair judgment.')],
 [('load','advantage','Both exert unequal influence on the system.',3),('beam','judgment','Both are systems whose state can be affected.',2),('fulcrum','rules','Both support or structure the system.',3),('tilt','bias','Both represent an imbalance.',3),('level','impartiality','Both represent a balanced state.',2)],
 [(1,1,'preserved','An unequal load influencing a beam maps to an advantage influencing judgment.'),(2,2,'preserved','Unequal loading causing tilt maps to advantage creating bias.'),(3,3,'preserved','A fulcrum supporting a beam maps to rules structuring judgment.'),(4,4,'preserved','A tilt toward the heavy side maps to bias favoring one party.')],
 'Class 05 slide 25 (BALANCE → JUSTICE) and slide 29 (polarity / bias failure modes); this is an authored contextual example.')

# 12. Deliberately poor mapping: CLEANLINESS -> CAREER SALARY
add_case('C12','Deliberately poor mapping','A clean salary package was discussed at the review.',
 'The intended target is compensation and salary structure. The cleanliness graph is deliberately imposed without a licensed relation-level correspondence.',
 'CLEANLINESS','CAREER SALARY','deliberately_poor',
 [('stain','stain','contaminant'),('surface','surface','surface'),('cleaner','cleaner','agent'),('cleaning','cleaning','process'),('clean_surface','clean surface','result')],
 [('stain','marks','surface','A stain marks a surface.'),('stain','contaminates','surface','A stain contaminates a surface.'),('cleaner','removes','stain','Cleaning removes a stain.'),('cleaning','restores','clean_surface','Cleaning restores a clean surface.')],
 [('salary','salary package','compensation'),('bonus','bonus','compensation_part'),('employee','employee','agent'),('review','performance review','process'),('contract','employment contract','document'),('employer','employer','agent')],
 [('employer','pays','salary','An employer pays salary.'),('bonus','supplements','salary','A bonus supplements salary.'),('review','evaluates','employee','A review evaluates an employee.'),('contract','specifies','salary','A contract specifies compensation.')],
 [('surface','salary','Only a loose association between a surface and a compensation package.',1),('stain','bonus','No functional role correspondence; lexical association only.',1),('cleaning','review','Both are processes, but their functions differ.',1),('clean_surface','contract','No valid role correspondence.',1)],
 [(1,0,'omitted','A stain marking a surface has no target relation in the salary graph.'),(2,0,'omitted','Contamination has no functional counterpart in compensation.'),(3,0,'omitted','The cleaning-agent role has no mapped counterpart in the salary graph.'),(4,0,'omitted','Restoring cleanliness has no counterpart in specifying compensation.')],
 'Class 05 slide 40 explicitly proposes CLEANLINESS → CAREER SALARY as a deliberately poor mapping.')

# 13. Literal pressure: context negative control
add_case('C13','Literal pressure in a tank','The mechanic checked the pressure inside the tank.',
 'Pressure is a measurable physical condition in a mechanical system. This is a literal control, not a metaphorical target.',
 'PHYSICAL FORCE / PRESSURE','MECHANICAL SYSTEM','context_shift_literal_control',
 [('fluid','fluid','physical_agent'),('pressure','pressure','physical_force'),('wall','tank wall','boundary'),('tank','tank','container'),('gauge','pressure gauge','instrument')],
 [('fluid','exerts_force_on','wall','Fluid pressure acts on the tank wall.'),('pressure','acts_on','wall','Pressure acts on the wall.'),('gauge','measures','pressure','The gauge measures pressure.'),('tank','contains','fluid','The tank contains the fluid.')],
 [('fluid2','fluid in tank','physical_agent'),('pressure2','measured pressure','physical_force'),('wall2','tank wall','boundary'),('tank2','tank','container'),('mechanic','mechanic','observer')],
 [('fluid2','exerts_pressure_on','wall2','Fluid exerts pressure on the tank wall.'),('pressure2','acts_on','wall2','Pressure acts on the wall.'),('mechanic','checks','pressure2','The mechanic checks the pressure.'),('tank2','contains','fluid2','The tank contains the fluid.')],
 [('fluid','fluid2','Same physical agent.',3),('pressure','pressure2','Same measurable physical condition.',3),('wall','wall2','Same physical boundary.',3),('tank','tank2','Same container.',3)],
 [(1,1,'preserved','The physical force relation is retained.'),(2,2,'preserved','Pressure acts on the same kind of wall.'),(3,3,'preserved','The gauge/measurement role is represented by the mechanic checking the reading.'),(4,4,'preserved','The tank retains its containment relation.')],
 'Class 05 slide 27 literal pressure example. Used as a negative control: a high structural score does not establish that the sentence is metaphorical.')

# Add the intended inference required by the seminar case-selection instructions.
inference_by_case = {
 'C01':'A consequential career decision can redirect the person’s professional trajectory.',
 'C02':'Being on the right track means that current actions constitute appropriate progress toward promotion.',
 'C03':'A roadblock represents a constraint that blocks progress toward a planned goal.',
 'C04':'A career crossroads represents a decision point with alternative professional directions.',
 'C05':'Rehabilitation is a goal-directed journey; pain can slow progress without cancelling the goal of returning to violin playing.',
 'C06':'A temporary interruption is a stopover in a longer process, so progress can resume afterward toward the same goal.',
 'C07':'Social pressure can act like force and lead a person to change a stated position.',
 'C08':'Social pressure constrains a person’s decision, although the person may still resist or refuse.',
 'C09':'Being inside a research community represents membership and participation, while the boundary distinguishes members from non-members.',
 'C10':'An investigation can remove suspicion from a person’s reputation, as cleaning removes a stain from a surface.',
 'C11':'A fair decision should consider competing claims in a balanced way; unequal consideration can create bias.',
 'C12':'The cleanliness source graph licenses no valid inference about salary or compensation; the proposed mapping is deliberately inapt.',
 'C14':'Unequal influence on a decision is represented as a tilt, and the tilt corresponds to bias favoring one party.',
 'C13':'The sentence describes measurable physical pressure in a tank and licenses no metaphorical inference.'
}
for case in cases:
    case['intended_inference'] = inference_by_case[case['case_id']]

# Exit ticket source graph extension: existing PATH graph + 4 requested concepts.
exit_nodes = [
 {'node_id':'S02','label':'Traveller','node_type':'agent','status':'existing'},
 {'node_id':'C07','label':'Route','node_type':'trajectory','status':'existing'},
 {'node_id':'C01','label':'Starting point','node_type':'origin','status':'existing'},
 {'node_id':'C13','label':'Destination','node_type':'endpoint','status':'existing'},
 {'node_id':'S03','label':'Road milestone','node_type':'progress_marker','status':'existing'},
 {'node_id':'S04','label':'Obstacle','node_type':'impediment','status':'existing'},
 {'node_id':'S05','label':'Companion','node_type':'co_traveller','status':'exit_ticket_addition'},
 {'node_id':'S06','label':'Turning point','node_type':'direction_change','status':'exit_ticket_addition'},
 {'node_id':'S07','label':'Stopover / intermediate stop','node_type':'temporary_pause','status':'exit_ticket_addition'},
 {'node_id':'S08','label':'Fork / crossroads','node_type':'junction','status':'exit_ticket_addition'},
 {'node_id':'S09','label':'Alternative route A','node_type':'alternative_path','status':'exit_ticket_addition'},
 {'node_id':'S10','label':'Alternative route B','node_type':'alternative_path','status':'exit_ticket_addition'},
]
exit_edges = [
 ('S02','starts_at','C01','Traveller begins at the starting point.','existing'),
 ('S02','traverses','C07','Traveller moves along the route.','existing'),
 ('C07','leads_to','C13','The route leads to the destination.','existing'),
 ('S04','blocks','C07','An obstacle blocks movement along the route.','existing'),
 ('S03','marks_progress_on','C07','A milestone marks progress along the route.','existing'),
 ('S05','travels_with','S02','A companion accompanies the traveller.','exit_ticket_addition'),
 ('S02','reaches','S06','The traveller reaches a turning point.','exit_ticket_addition'),
 ('S06','changes_direction_of','C07','A turning point changes the direction of the route.','exit_ticket_addition'),
 ('S02','pauses_at','S07','The traveller makes an intermediate stop.','exit_ticket_addition'),
 ('S02','resumes_from','S07','The traveller continues after the stopover.','exit_ticket_addition'),
 ('C07','branches_at','S08','The route splits at a fork.','exit_ticket_addition'),
 ('S08','offers','S09','The fork provides one alternative route.','exit_ticket_addition'),
 ('S08','offers','S10','The fork provides another alternative route.','exit_ticket_addition'),
]

# Mark target relations that have a preserved counterpart, are involved in a contradiction, or remain uncovered/extended.
for row in target_edges:
    if 'edge_id' not in row:
        continue
    related = [t for t in edge_tests if t['target_edge_id'] == row['edge_id']]
    if any(t['status'] == 'preserved' for t in related):
        row['coverage_status'] = 'preserved'
    elif any(t['status'] == 'conflicted' for t in related):
        row['coverage_status'] = 'conflicted'
    else:
        row['coverage_status'] = 'extended_or_uncovered'

# Generic writer
def write_csv(path, rows):
    if not rows:
        return
    fields=[]
    for row in rows:
        for k in row:
            if k not in fields: fields.append(k)
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader(); w.writerows(rows)

write_csv(ROOT/'data/cases.csv', cases)
# Split node and edge records for clean graph CSVs.
write_csv(ROOT/'data/source_nodes.csv', [r for r in source_edges if 'node_id' in r])
write_csv(ROOT/'data/source_edges.csv', [r for r in source_edges if 'edge_id' in r])
write_csv(ROOT/'data/target_nodes.csv', [r for r in target_edges if 'node_id' in r])
write_csv(ROOT/'data/target_edges.csv', [r for r in target_edges if 'edge_id' in r])
write_csv(ROOT/'data/mappings.csv', mappings)
write_csv(ROOT/'data/edge_tests.csv', edge_tests)
write_csv(ROOT/'data/exit_ticket_source_nodes.csv', exit_nodes)
write_csv(ROOT/'data/exit_ticket_source_edges.csv', [
 {'edge_id':f'EXIT_{i:02d}','source_node':a,'relation':r,'target_node':b,'provenance':p,'evidence':ev}
 for i,(a,r,b,ev,p) in enumerate(exit_edges,1)
])
write_csv(ROOT/'data/weight_profiles.csv', [
 {'profile':'balanced','alpha':0.40,'beta':0.30,'gamma':0.30},
 {'profile':'preservation_heavy','alpha':0.70,'beta':0.15,'gamma':0.15},
 {'profile':'coverage_heavy','alpha':0.15,'beta':0.70,'gamma':0.15},
])
print('Created',len(cases),'cases,',len([r for r in source_edges if 'edge_id' in r]),'source edges,',len([r for r in target_edges if 'edge_id' in r]),'target edges,',len(mappings),'node mappings,',len(edge_tests),'edge tests.')
