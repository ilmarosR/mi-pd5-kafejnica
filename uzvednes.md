# Atkārtoti izmantojamas uzvedņu veidnes

Izvēlies piemērotu veidni un aizstāj laukus `<...>` ar sava uzdevuma informāciju. Failu un testu ierobežojumus norādi konkrēti.

## 1. Plāns pirms koda

```text
Uzdevums: <ko vēlos panākt>.
Izlasi AGENTS.md un <prasību faili un sadaļas>.
Apskati šos failus: <faili>.

NERAKSTI KODU, nemaini failus un neinstalē bibliotēkas.
Sagatavo plānu cilvēkam bez programmēšanas pieredzes:
1) Kuri faili būs jāizveido vai jāmaina un kāpēc?
2) Kādas funkcijas vai darbības būs vajadzīgas?
3) Kādas ievades pārbaudes un kļūdu atbildes būs vajadzīgas?
4) Kā tiks ievēroti ierobežojumi: <ierobežojumi>?
5) Kā rezultātu pārbaudīs ar <testa komanda> un manuāli: <pārbaudes scenārijs>?

Ja prasības nav skaidras, uzdod līdz pieciem precizējošiem jautājumiem,
nevis izdomā atbildes pats. Pirms katras komandas paskaidro, ko tā darīs.
Pēc plāna gaidi manu apstiprinājumu pirms koda rakstīšanas.
```

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

```text
Īsteno funkcionalitāti: <funkcionalitātes apraksts>.
Izlasi AGENTS.md un <prasību faili un sadaļas>.
Ja iepriekš apstiprināts plāns, ievēro to: <plāns vai atsauce uz to>.

Drīksti izveidot vai mainīt TIKAI: <faili>.
Nemaināmie faili un mapes: <aizliegtie faili un mapes>.
Tehnoloģijas: <atļautās tehnoloģijas>.
Papildu ierobežojumi: <ierobežojumi>.
Sagaidāmais rezultāts: <konkrēti pieņemšanas kritēriji>.

Ja nepieciešams mainīt citu failu vai prasība nav skaidra,
vispirms paskaidro iemeslu un pajautā man. Neveido Git commit un neveic push.
Pirms katras komandas paskaidro, ko tā darīs.

Pēc ieviešanas palaid: <testa komanda>.
Ja tests neizdodas, labo tikai atļauto lietotnes kodu, nevis testus,
un palaid pārbaudi atkārtoti. Ja pārbaudi nevar palaist, norādi iemeslu;
neapgalvo, ka testi izdevās.

Beigās īsi norādi:
- kurus failus mainīji un ko tie dara;
- kādi testi palaisti un kāds ir to rezultāts;
- kura pārbaude kodā atbilst kuram testam;
- kā manuāli pārbaudīt: <pārbaudes scenārijs>.
```

## 3. Precīza izmaiņa vienā failā

```text
Izlasi AGENTS.md. Maini TIKAI failu <fails>.
Prasība: <precīzs izmaiņas apraksts>.
Sagaidāmais rezultāts: <kā jādarbojas vai jāizskatās pēc izmaiņas>.

Nemaināmās lietas šajā failā: <nosaukumi, struktūra vai uzvedība, kas jāsaglabā>.
Nemaināmie citi faili: <faili vai mapes>.
Neveic nesaistītu pārveidošanu, neinstalē bibliotēkas,
neveido Git commit un neveic push.

Ja izmaiņu nevar izdarīt tikai norādītajā failā vai prasība nav skaidra,
pirms izmaiņām paskaidro iemeslu un pajautā man.
Pirms katras komandas paskaidro, ko tā darīs.

Pēc izmaiņas palaid: <testa komanda vai “testi nav nepieciešami”>.
Manuālā pārbaude: <pārbaudes soļi un sagaidāmais rezultāts>.
Beigās parādi mainītās rindas ar rindu numuriem un īsi paskaidro izmaiņu.
Norādi pārbaudes rezultātu un apstiprini, ka citi faili nav mainīti.
```
