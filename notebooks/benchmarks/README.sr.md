# Benchmarkovi

[English](README.md) | **Srpski**

Benchmarkovi se pokreću odvojeno od pipeline-a koji obrađuje jedan slučaj. [Izdvajanje simptoma](symptom-extraction/README.sr.md) poredi jezičke modele koji iz teksta pacijenta izdvajaju prisutne i poricane simptome. [Semantičko mapiranje](semantic-mapping/README.sr.md) podržava konfiguracije sa tačno određenim revizijama modela, fiksni snimak ontologije, izbor praga uz grupisanje povezanih primera i poređenje sačuvanih pokretanja. [Zaključivanje o bolestima](disease-inference/README.sr.md) boduje zamrznut snimak veza bolest–simptom iz grafa istim pravilima rangiranja i filtriranja kao pipeline, i eksplicitno prikazuje izjednačenja i uzdržavanja. [UQM benchmark](uqm/README.sr.md) pravi slučajeve sa poznatim odgovorom, formulisane kako bi ih pacijent rekao, da proveri da li status UQM-a razdvaja pouzdane od nepouzdanih rezultata. Zajedničke funkcije za mapiranje, zaključivanje i evaluaciju nalaze se u `notebooks/shared`.

Koristi postojeće notebook okruženje projekta. Posle izmena napravljenih izvan editora, ponovo učitaj otvorene notebookove sa diska i restartuj njihove kernele pre pokretanja svih ćelija. Skupove podataka, konfiguracije, izlaze i opise čuvaj uz odgovarajući benchmark.
