# Projektiraportti: Ohjelmistotuotanto 2026
**Projektin osallistujat:** Yanny Fang, Priscilla Viitanen, Ian Dulin, Vilho Väätänen, Jami Passi

## Projektin tausta ja työskentelytapa
Projektissa toteutettiin järjestelmää väitöskirjaopiskelija Pookin tarpeisiin. Järjestelmän tarkoituksena oli auttaa häntä pitämään väitöskirjassa käytetyt lähdeviitteet järjestyksessä ja tuottamaan ne tutkielmaan sopivassa muodossa.

Projekti eteni neljässä sprintissä. Työskentelimme pääosin etänä ja pidimme etäkokouksia yleensä kerran tai kaksi viikossa. Niissä keskustelimme työn etenemisestä, ryhmän kuulumisista ja tehtävien jaosta. Lisäksi kokoonnuimme ainakin kerran viikossa paikan päällä sprint review:hun, koodikatselmointiin ja sprintin retrospektiiviin.

Tehtävät jaettiin ryhmän kesken melko tasaisesti. Tehtävien valinnassa huomioitiin ryhmäläisten kiinnostus ja käytettävissä oleva aika, ja etenimme usein käyttäjätarinoiden mukaisessa järjestyksessä.

### Sprint 1

Sprintin tavoitteena oli saada projekti käyntiin, tutustua tiimiläisiin ja sopia yhteisistä toimintatavoista, kuten viestintäkanavasta ja pelisäännöistä. Samalla suunniteltiin viitteiden tietomalli ja toteutettiin viitteen lisäys ja tallennus syötteen tarkistuksineen. Ensimmäinen käyttäjätarina saatiin valmiiksi, ja asiakas oli tyytyväinen tuotteen senhetkiseen tilanteeseen.

Työskentelyn alussa tehtävien sisältö ja työnjako olivat osalle ryhmästä epäselviä. Työ jakautui epätasaisesti, aikataulutus oli heikkoa ja tehtävien tekeminen jäi myöhäiseksi. Viestintä ei ollut riittävää: Daily Scrum -keskusteluissa puhuttiin vähän, eikä kaikilla ollut selkeää käsitystä siitä, mitä muut tekivät. Tämä vaikeutti tehtävien etenemisen ja toisistaan riippuvien töiden yhteensovittamista. Lisäksi osa ryhmäläisistä olivat epävarmoja miten luodaan oma Git-haara, mikä viivästytti töiden aloittamista.

Retrossa kehityskohteiksi kirjattiin tehtävien selkeämpi ja tasaisempi jakaminen, valmiista tehtävistä ilmoittaminen Telegramissa sekä seuraavan sprintin tehtävien suunnittelu perjantaihin mennessä. Lisäksi ehdotettiin kahta säännöllistä scrum-palaveria viikossa: maanantaina klo 12 ja keskiviikkona erikseen sovittavana aikana.

### Sprint 2

Sprintin aikana toteutettiin viitteiden listaus ja yksittäisen viitteen tarkastelu, viitteiden lisäys, muokkaus ja poisto sekä .bib-tiedoston vienti validointeineen ja testeineen. Sprinttiin kuului viisi käyttäjätarinaa, jotka oli jaettu backlogissa pienemmiksi tehtäviksi. Edellisestä sprintistä opittua hyödynnettiin: aikataulutus selkeytyi, viestintä ja työn läpinäkyvyys paranivat ja tehtävät jaettiin selvästi käyttäjätarinoiden mukaan. 

Kehitettävää löytyi kuitenkin käyttäjätarinoiden huolellisessa lukemisessa. Kaksi tarinaa oli tällä kertaa samankaltaisia, minkä vuoksi yhden ryhmäläisen työmäärä jäi muita pienemmäksi. Lisäksi keskityttiin toiminnallisuuksien toteuttamiseen, minkä vuoksi Pylintin ajaminen unohtui. Teknisesti haastavaa oli BibTeX-muoto, joka oli osa ryhmäläisille uusi asia, ja sen kanssa jouduttiin kamppailemaan viitteiden muotoilun ja .bib-tiedoston viennin toteuttamisessa.

Seuraavaa sprinttiä varten sovittiin, että kaikki lukevat käyttäjätarinat huolellisesti, tutustuvat dokumentaatioon etukäteen ja pyytävät apua, jos työssä jää jumiin.

### Sprint 3

Sprintin tehtävät liittyivät viitteiden suodattamiseen ja hakemiseen, tunnisteisiin, DOI- ja verkko-osoitteiden metatietojen hakemiseen, aakkosjärjestykseen ja pakollisten kenttien merkintään sekä testeihin. Sprint 2:n selkeytynyt aikataulutus ja työnjako toimivat hyvin myös tällä kertaa, käyttäjätarinat tarkistettiin huolellisesti ja asiakas oli tyytyväinen tuloksiin.

Teknisenä ongelmana yhden tehtävän CI-tarkistukset eivät menneet läpi: testi doi_flow_test.py kaatui virheeseen "no such table: tags", koska /new_reference-reitti käyttää nyt tageja. Lisäksi haarassa oli konflikteja main-haaran kanssa, ja Pylint-tarkistus epäonnistui. Selvittäminen viivästyi, joten pull requestin tarkistus jäi myöhäiseksi ja asia huomattiin vasta päivää ennen sprint review:ta. Myös arvostelukriteerien viimeistelyvaatimukset jäivät osin tarkistamatta, sillä linkit Robot Framework -tiedostoihin puuttuivat.

Retron kehityskohteiksi kirjattiin, että tapaamisista pois jäämisestä ilmoitetaan etukäteen, arvostelukriteerit luetaan huolellisesti ja apua pyydetään heti, jos tehtävässä tulee ongelmia. Pull requestit tulisi myös tarkastaa ajoissa, jotta puutteet ehditään huomata ja korjata ennen sprint review:ta.

### Sprint 4

Sprintin aikana viimeisteltiin BibTeX-ominaisuutta: lisättiin viitteiden valintakontrollit ja BibTeX-esikatselupaneeli, mahdollistettiin vain valittujen viitteiden vienti ja testattiin toiminnot. Lisäksi parannettiin saavutettavuutta, jotta valintakontrollit toimivat näppäimistöllä ja ruudunlukijalla ja esikatselun päivitykset ilmoitetaan saavutettavasti.

Sprintissä ei ollut merkittäviä ongelmia, koska se oli aiempia kevyempi ja keskittyi olemassa olevan työn viimeistelyyn. Tehtävät jaettiin joustavasti sen mukaan, mitä kukin ehti tehdä.

Loppudemoa varten ryhmä tapasi etukäteen ja suunnitteli yhdessä, miten työ esitetään. Samalla tehtiin tarvittavat valmistelut, kuten testidatan lisääminen esitystä varten.

### Mikä sujui hyvin?

Projektin vahvuuksia olivat hyvä ilmapiiri ja ryhmäläisten sitoutuminen. Alussa työ jakautui epätasaisesti, mutta työnjako ja viestintä paranivat sprintistä toiseen. Kun joku ei tilapäisesti ehtinyt ottaa yhtä paljon töitä, tilanteeseen joustettiin luontevasti.

Erityisen hyvin toimi ryhmän sisäinen viestintä. Kaikki olivat aktiivisia sekä Telegramissa että GitHubissa, minkä ansiosta tiedonkulku pysyi sujuvana ja työn eteneminen läpinäkyvänä. Lisäksi ryhmällä oli hyvin säännölliset tapaamiset, ja retrospektiivit pidettiin joka sprintissä huolellisesti, mikä auttoi kehittämään yhteisiä toimintatapoja läpi projektin.

### Mitä pitäisi parantaa seuraavaa kertaa varten?

Projektin alussa yksi keskeisistä haasteista oli viestintä: kommunikointi oli alkuvaiheessa vaikeaa, eikä siihen kiinnitetty heti alusta alkaen riittävästi huomiota. Seuraavassa projektissa viestintään ja yhteisten toimintatapojen sopimiseen kannattaa panostaa jo ensimmäisestä sprintistä lähtien, jotta yhteistyö lähtee sujuvammin liikkeelle.

Toinen merkittävä oppi liittyy kriteerien ja dokumentaation tarkistuslistan huolelliseen lukemiseen ennen työhön ryhtymistä. Projektin aikana osa tehtävistä aloitettiin suoraan käyttäjätarinoiden pohjalta ilman, että kaikki olivat tutustuneet kriteereihin ja tarkistuslistaan, minkä vuoksi pisteitä vähennettiin asioista, jotka olisi pitänyt tietää etukäteen. Jatkossa nämä olisi hyvä käydä läpi aina ennen varsinaisen toteutuksen aloittamista.

Työn aikataulutuksen osalta pull requesteja (PR) tulisi tehdä aiemmin. Koska PR:t jäivät ajoittain todella myöhäisiksi tai jopa viime hetkeen, jatkossa niille kannattaa asettaa selkeämmät aikataulut, jotta tarkistukselle ja mahdollisille korjauksille jää riittävästi aikaa. Lisäksi ryhmässä pitäisi pitää matala kynnys sekä avun pyytämiseen että sen tarjoamiseen: apua on hyvä pyytää aina tarvittaessa ja vastaavasti tarjota muille aina, kun siihen on tilaisuus.

### Mitä opimme?

Projekti tarjosi monipuolisen katsauksen ohjelmistokehityksessä käytettäviin työkaluihin ja teknologioihin. Teknisellä puolella opimme muun muassa OKD-klusterin käytöstä, Robot Framework -testauksesta ja Git-haarojen hyödyntämisestä ryhmäprojektissa. Lisäksi kertasimme web-ohjelmointia ja saimme käytännön kokemusta CI-putkesta, Pylintistä sekä BibTeX-muotoilusta ja viitteiden käsittelystä.

Erityisen hyödylliseksi ja kiinnostavaksi osoittautui kuitenkin Scrum-käytäntöjen ja sprinttien konkreettinen oppiminen. Saimme käytännön ymmärrystä siitä, miten projekti etenee iteraatioittain käyttäjätarinoista ja backlogista valmiiksi toiminnallisuuksiksi, sekä siitä, miten koodikatselmoinnit (pull requestit), retrospektiivit ja toimiva viestintä tukevat sujuvaa ryhmätyötä.

### Mitä olisimme halunneet oppia?

Koska tehtävät jaettiin projektissa eri osa-alueisiin ryhmäläisten kesken, moni asia jäi yksittäisen jäsenen kohdalla osittain pintaraapaisuksi. Olisimme halunneet syventää osaamista tasaisemmin kaikilla osa-alueilla sen sijaan, että jokainen perehtyi syvällisesti lähinnä omiin vastuutehtäviinsä.

Käytännössä tämä näkyi esimerkiksi OKD-klusterin kohdalla: osa ryhmästä pääsi työskentelemään sen parissa, kun taas toiset eivät tehneet sitä kertaakaan. Olisikin ollut arvokasta saada tasapuolisemmin käytännön kokemusta myös ympäristö- ja infrastruktuuripuolesta, kuten OKD-klusterista ja CI-putken konfiguroinnista, sekä syventyä oman vastuualueen ulkopuolisiin tehtäviin.

### Mikä tuntui turhalta?

Kokonaisuudessaan projektin vaiheet ja kurssin käytännöt tuntuivat pääosin perustelluilta ja hyödyllisiltä, eikä varsinaista turhaa tekemistä juuri noussut esiin.

Ainoana turhana käytäntönä koettiin päivittäinen daily scrum. Opiskelijaprojektissa työ ei edennyt joka päivä yhtä tiiviisti, ja alussa keskustelua syntyi vähän. Siksi siirryimme kahteen viikoittaiseen palaveriin ja aktiiviseen tiedonvaihtoon Telegramissa, mikä toimi selvästi paremmin. Alussa pidimme myös paljon ja pitkiä tapaamisia, mutta loppua kohden lyhyet ja säännölliset tapaamiset riittivät.
