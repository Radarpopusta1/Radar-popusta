import random, re

BRENDOVI = ("nike","air max","air force","jordan","adidas","ultraboost","samba","gazelle","new balance","skechers","puma","reebok","asics","salomon","under armour","converse","vans","hoka","bosch","makita","dewalt","einhell","black+decker","metabo","karcher","parkside","chicco","cybex","maxi cosi","peg perego","kinderkraft","inglesina","avent","pampers","lego","playmobil","hot wheels","barbie","samsung","lg ","sony","philips","xiaomi","apple","iphone","lenovo","hp ","asus","acer","jbl","playstation","ps5","nintendo","dyson","delonghi","tefal","rowenta","gorenje","beko","dior","chanel","versace","hugo boss","armani","calvin klein","paco rabanne","carolina herrera","ysl","lancome","tom ford","jean paul gaultier","la roche","bioderma","eucerin","cerave","vichy","uriage","avene","optimum","dymatize","scitec","biotech","michelin","continental","goodyear","bridgestone","pirelli","tommy hilfiger","guess","lacoste","levis","diesel","replay","napapijri","the north face","columbia","jack wolfskin","helly hansen","superdry","gant","ralph lauren","timberland","pepe jeans","boss","emporio armani","liu jo","karl lagerfeld","zara","mango","reserved","sinsay","mohito","h&m","legend","mona","sonax","turtle wax","liqui moly","motul","castrol","varta","exide","dunlop","hankook","sava","tigar","samsonite","american tourister")
SR_HITOVI = ('patike','trenerka','busilica','bušilica','brusilica','srafilica','šrafilica','testera','kompresor','set alata','gedore','aku busilica','aku bušilica','udarna busilica','udarna bušilica','hilti','cirkular','ubodna testera','motorna testera','aparat za varenje','inverter','perac pod pritiskom','perač pod pritiskom','hidropak','pumpa za vodu','agregat','kosilica','kosačica','trimer','duvac lisca','duvač lišća','prskalica','merdevine','laserski nivelir','glodalica','blanja','polirka','cekic','čekić','kljuc','ključ','klesta','klešta','srafciger','šrafciger','baterija 18v','kofer za alat','kolica','auto sedi','krevetac','hranilica','pelene','trotinet','lego','tricikl','guralica','monitor za bebe','sterilizator','pumpica za izmlazanje','televizor','smart tv','air fryer','friteza','usisiva','aparat za kafu','espresso','pametni sat','smartwatch','slusalic','slušalic','laptop','playstation','ps5','monitor','tastatura','projektor','soundbar','zvucnik','zvučnik','pegla','parna stanica','masina za ves','mašina za veš','masina za sudove','frizider','frižider','klima','grejalica','konvektor','radijator','preciscivac vazduha','prečišćivač vazduha','mikrotalasna','blender','mikser','parfem','eau de parfum','whey','protein','kreatin','kolagen','omega','magnezijum','tlakomer','inhalator','elektricna cetkica','garnitura','krevet','dusek','dušek','ormar','komoda','fotelja','trpezarij','tepih','posteljina','zimske gume','letnje gume','all season','sve sezone','skije','pancerice','ski jakna','ski pantalone','ski oprema','sobni bicikl','traka za trcanje','tegovi','bucice','bućice','kofer','zimska jakna','perjana jakna','ranac','torba','akumulator','motorno ulje','auto kozmetika','patosnice','brisaci','punjac akumulatora','krovni kofer','lanci za sneg','kamera za auto','kaput','dukserica','farmerke','haljina','prsluk')

def odredi_sobu(naslov, kat="", def_soba=6):
    t = (str(naslov) + " " + str(kat)).lower()
    if any(w in t for w in ("zimske gume","letnje gume","all season","sve sezone","autogume","tirendo","205/55","195/65","225/45","akumulator","motorno ulje","lanci za sneg","patosnice","auto kozmetika")) or (any(r in t for r in ("r15","r16","r17","r18")) and any(g in t for g in ("gum","pneumatik","michelin","continental","goodyear","bridgestone","pirelli","dunlop","hankook","sava","tigar"))): return 271, "#auto"
    if any(w in t for w in ("bušilic","busilic","brusilic","testera","šrafilic","srafilic","kompresor","varenje","agregat","hidropak","perač pod pritiskom","perac pod pritiskom","trimer","kosačic","kosacic","kosilic","gedor","set alata","makita","dewalt","einhell","metabo","parkside","hilti","okov","woby","uradi sam","bosch gsr","bosch gbh","bosch gws","ključ","ključevi","odvijač","klešta","čeki","burgij","libela","kruna","glodalic","brusilic","šlajfer","kompresor","kosačic","kosacic")): return 1188, "#alati"
    if any(w in t for w in ("lego","igračk","igrack","lutk","playmobil","hot wheels","barbie","slagalic","društvena igra","drustvena igra","plišani","plisani","tricikl","guralica")): return 7, "#igracke"
    if any(w in t for w in ("pelene","pampers","kolica za bebe","dečija kolica","decija kolica","auto sediste","auto sedište","krevetac","hranilica","sterilizator","pumpica za izmlazanje","chicco","cybex","peg perego","kinderkraft","maxi cosi")): return 4, "#bebe"
    if any(w in t for w in ("patik","sneaker","kopačk","kopack","trenerk","dres","nike","adidas","puma","reebok","asics","salomon","under armour","new balance","skechers","skije","pancerice","ski jakna")): return 2, "#patike"
    if any(w in t for w in ("parfem","eau de parfum","eau de toilette","krema za lice","serum","šampon","sampon","šmink","smink","maskara","kozmetik")): return 750, "#parfemi"
    if any(w in t for w in ("whey","protein","kreatin","kolagen","omega","magnezijum","vitamin","suplement","tlakomer","inhalator","apotek","zdravlj")): return 274, "#apoteke"
    if any(w in t for w in ("televizor","smart tv","laptop","telefon","iphone","samsung galaxy","slušalic","slusalic","frižider","frizider","veš mašin","ves masin","mašina za sudove","usisivač","usisivac","air fryer","friteza","aparat za kafu","espresso","klima","monitor","playstation","ps5","pegla","mikser","blender")): return 6, "#tehnika"
    if any(w in t for w in ("garnitura","krevet","dušek","dusek","ormar","komoda","fotelja","trpezarij","stolica","tepih","zavesa","posteljina","nameštaj","namestaj","tiganj","šerpa","serpa")): return 250, "#kuca"
    if any(w in t for w in ("helank","šorts","sorts","grudnjak","sportski top","halter","bodi","komplet","haljin","jakn","majic","džemper","dzemper","duks","farmer","pantalone","cipele","čizme","cizme","sandale","torb","ranac","kofer","kaput","prsluk","sako","suknja","novčanik","novcanik","čarape","carape","kapa")): return 9, "#moda"
    tags = {271:"#auto",9:"#moda",750:"#parfemi",3:"#parfemi",274:"#apoteke",4:"#bebe",7:"#igracke",6:"#tehnika",2:"#patike",250:"#kuca",1188:"#alati",8:"#putovanja",5:"#marketi"}
    s = int(def_soba) if str(def_soba).isdigit() else 6
    return s, tags.get(s, "#akcija")

def parsiraj_cenu(s):
    if not s: return 0.0
    nums = re.findall(r"[0-9]+[.,]?[0-9]*", str(s).replace(" ", ""))
    if not nums: return 0.0
    v = nums[0]
    if "," in v and "." in v:
        v = v.replace(".", "").replace(",", ".") if v.rfind(",") > v.rfind(".") else v.replace(",", "")
    elif "." in v and len(v.split(".")[-1]) == 3:
        v = v.replace(".", "")
    elif "," in v:
        v = v.replace(",", ".")
    try: return float(v)
    except Exception: return 0.0

