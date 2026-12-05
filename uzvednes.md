# Uzvedņu veidnes darbam ar MI aģentu

Atkārtoti izmantojamas veidnes. Laukus `<...>` aizstāj ar savām vērtībām.
Pirms katras veidnes, ja aģents to nedara pats: „Izlasi AGENTS.md un ievēro tā noteikumus.”

## 1. Plāns pirms koda

Lieto, pirms aģents sāk rakstīt kodu jaunai daļai. Aģentu atver plāna vai jautājumu režīmā.

```
Izlasi <prasību fails> sadaļas <sadaļas>. NERAKSTI KODU un nemaini failus.
Uzraksti plānu:
1) kurus failus izveidosi vai mainīsi: <gaidāmie faili>;
2) kādas funkcijas būs un ko katra dara;
3) kādas pārbaudes notiks un kādu rezultātu vai statusa kodu katra atgriezīs;
4) kā tiks ievēroti precizējumi <precizējumi, piem. P1–P4>;
5) ar kuru komandu to pārbaudīs: <testa komanda>.
Ja prasībās kaut kas nav skaidrs, uzdod līdz <skaits> jautājumiem.
```

Pēc atbildes: salīdzini plānu ar prasībām, lūdz papildināt trūkstošo un tikai tad ļauj rakstīt kodu.

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

Lieto, kad plāns ir apstiprināts. Aģentu pārslēdz darba (Agent) režīmā.

```
Plāns apstiprināts. Izveido <funkcionalitāte> pēc plāna.
Drīkst mainīt vai izveidot tikai: <atļautie faili>.
Nemaini: <aizliegtie faili, piem. testi.py, sakuma_dati.sql>.
Neinstalē jaunas bibliotēkas. Neveido commit un neizpildi git push.
Pēc tam palaid: <testa komanda>.
Ja tests neizdodas, labo <atļautie faili>, nevis testus.
Beigās uzraksti: kurus failus mainīji, kura pārbaude atbilst kuram testam
un kā es to varu pārbaudīt pats.
```

Pēc atbildes: pats palaid `<testa komanda>`, pārbaudi `git status` un `git diff --stat`,
tad izveido commit.

## 3. Precīza izmaiņa vienā failā

Lieto nelielai izmaiņai, kurai jāskar tikai viens fails.

```
Maini TIKAI failu <fails>.
Prasība: <precīzs apraksts, piem. krāsas, izmēri, teksts>.
Nemaini <citi faili> un <nosaukumi, kurus nedrīkst mainīt, piem. klašu nosaukumus>.
Pēc izmaiņas parādi, kuras rindas mainīji, un palaid: <testa komanda>.
```

Pēc atbildes: `git diff --stat` jārāda tikai `<fails>`; pārbaudi rezultātu
(piem. pārlūkā ar Ctrl+F5) un tad izveido commit.
