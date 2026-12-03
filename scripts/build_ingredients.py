"""Build data/ingredients.yaml from a curated list, verified against PubChem + RDKit.

Curated small molecules get SMILES from PubChem (explicit query names) and are
validated with RDKit. Mixtures, polymers, extracts and particles are kept with
`smiles: null` and source `mixture_or_polymer` — honest data curation.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core/src"))

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.error")

# (inci, category, synonyms, pct_min, pct_max, ph_range, incompatibilities, cost, note, pubchem_query)
M = [
    # water / solvents / humectants
    ("Water", "water", ["Aqua", "Eau"], 0, 100, None, [], 0.1, "Solvente universal.", "water"),
    ("Glycerin", "humectant", ["Glycerol", "Glicerina"], 0.5, 30, None, [], 2.0, "Umectante padrao-ouro.", "glycerol"),
    ("Propylene Glycol", "humectant", ["Propanodiol-1,2"], 0.5, 20, None, [], 2.5, "", "propylene glycol"),
    ("Butylene Glycol", "humectant", [], 0.5, 15, None, [], 3.0, "", "1,3-butanediol"),
    ("Pentylene Glycol", "humectant", [], 0.5, 5, None, [], 6.0, "Umectante com apoio antimicrobiano.", "1,2-pentanediol"),
    ("Propanediol", "humectant", ["1,3-Propanediol"], 0.5, 15, None, [], 4.0, "", "1,3-propanediol"),
    ("Dipropylene Glycol", "solvent", [], 0.5, 10, None, [], 3.0, "", "dipropylene glycol"),
    ("Ethoxydiglycol", "solvent", ["Diethylene Glycol Monoethyl Ether"], 0.5, 10, None, [], 4.0, "Solubilizante de ativos.", "diethylene glycol monoethyl ether"),
    ("Caprylyl Glycol", "humectant", [], 0.1, 1.5, None, [], 12.0, "Coadjuvante de conservacao.", "1,2-octanediol"),
    ("1,2-Hexanediol", "humectant", ["Hexanediol"], 0.2, 3, None, [], 10.0, "", "1,2-hexanediol"),
    ("Sorbitol", "humectant", [], 0.5, 10, None, [], 2.0, "", "sorbitol"),
    ("Urea", "active", [], 1, 20, None, [], 2.0, "Queratolitico em altas concentracoes.", "urea"),
    ("Alcohol", "solvent", ["Ethanol"], 0, 70, None, [], 1.5, "Desengordurante; alto % resseca.", "ethanol"),
    ("Isopropyl Alcohol", "solvent", [], 0, 30, None, [], 1.5, "", "isopropyl alcohol"),
    # acids / exfoliants
    ("Glycolic Acid", "active", [], 1, 10, (3.5, 5.0), ["Retinol", "Salicylic Acid"], 8.0, "AHA menor molecula; pH de trabalho 3.5-4.5.", "glycolic acid"),
    ("Lactic Acid", "active", [], 1, 10, (3.5, 5.0), ["Retinol"], 7.0, "AHA mais hidratante que o glicolico.", "lactic acid"),
    ("Mandelic Acid", "active", [], 1, 10, (3.5, 5.0), [], 15.0, "AHA maior, mais toleravel.", "mandelic acid"),
    ("Malic Acid", "active", [], 0.5, 5, None, [], 6.0, "", "malic acid"),
    ("Tartaric Acid", "active", [], 0.5, 5, None, [], 6.0, "", "tartaric acid"),
    ("Citric Acid", "active", ["2-Hydroxy-1,2,3-propanetricarboxylic acid"], 0.1, 5, None, [], 2.0, "Tambem ajustador de pH.", "citric acid"),
    ("Salicylic Acid", "active", ["BHA", "Acido salicilico"], 0.5, 2, (3.0, 4.5), ["Retinol"], 10.0, "BHA lipofilico; max 2% leave-on (EU).", "salicylic acid"),
    ("Azelaic Acid", "active", [], 1, 10, (4.0, 6.0), [], 25.0, "", "azelaic acid"),
    ("Sebacic Acid", "active", [], 0.5, 3, None, [], 8.0, "", "sebacic acid"),
    ("Tranexamic Acid", "active", [], 0.5, 3, (4.0, 7.0), [], 40.0, "Manchas: mecanismo anti-plasmina.", "tranexamic acid"),
    ("Kojic Acid", "active", [], 0.5, 2, (4.0, 6.0), [], 60.0, "Instavel ao calor e luz.", "kojic acid"),
    ("Ferulic Acid", "antioxidant", [], 0.5, 1, (3.0, 4.5), [], 80.0, "Estabiliza vitamina C.", "ferulic acid"),
    ("Phytic Acid", "active", [], 0.1, 1, None, [], 30.0, "Quelante e clareador suave.", "phytic acid"),
    ("Gluconolactone", "active", ["PHA"], 1, 10, (3.5, 5.5), [], 18.0, "PHA: exfoliacao mais toleravel.", "gluconolactone"),
    ("Lactobionic Acid", "active", ["PHA"], 1, 8, (3.5, 5.5), [], 35.0, "", "lactobionic acid"),
    ("Benzoic Acid", "preservative", [], 0.2, 0.5, (2.5, 5.0), [], 3.0, "Conservante acidodependente.", "benzoic acid"),
    ("Sorbic Acid", "preservative", [], 0.05, 0.6, (4.0, 6.5), [], 5.0, "", "sorbic acid"),
    ("Dehydroacetic Acid", "preservative", [], 0.05, 0.6, (4.0, 6.5), [], 9.0, "", "dehydroacetic acid"),
    # vitamins
    ("Niacinamide", "active", ["Nicotinamide", "Vitamina B3"], 2, 10, (5.0, 7.5), [], 12.0, "pH neutro; >10% nao adiciona beneficio comprovado.", "niacinamide"),
    ("Ascorbic Acid", "antioxidant", ["Vitamina C pura", "L-Ascorbic Acid"], 5, 20, (3.0, 3.8), ["Retinol", "Benzoyl Peroxide"], 30.0, "Instavel; exige pH baixo e embalagem opaca.", "ascorbic acid"),
    ("Sodium Ascorbyl Phosphate", "antioxidant", ["SAP"], 1, 5, (5.5, 7.5), [], 45.0, "Derivado estavel de vit C.", "sodium ascorbyl phosphate"),
    ("Ascorbyl Glucoside", "antioxidant", ["AA-2G"], 1, 5, (5.0, 8.0), [], 50.0, "", "ascorbyl glucoside"),
    ("Ascorbyl Tetraisopalmitate", "antioxidant", ["Tetrahexyldecyl Ascorbate", "VC-IP"], 1, 5, None, [], 120.0, "Lipofilico, pH neutro.", "ascorbyl tetraisopalmitate"),
    ("Retinol", "active", ["Vitamina A"], 0.05, 1, (5.0, 7.0), ["Glycolic Acid", "Salicylic Acid", "Benzoyl Peroxide", "Ascorbic Acid"], 200.0, "Sensivel a luz; introducao gradual.", "retinol"),
    ("Retinal", "active", ["Retinaldehyde"], 0.01, 0.1, (5.0, 7.0), ["Benzoyl Peroxide"], 400.0, "", "retinal"),
    ("Retinyl Palmitate", "active", [], 0.1, 1, None, [], 60.0, "Derivado mais suave e menos potente.", "retinyl palmitate"),
    ("Retinyl Acetate", "active", [], 0.1, 1, None, [], 60.0, "", "retinyl acetate"),
    ("Hydroxypinacolone Retinoate", "active", ["HPR", "Granactive Retinoid"], 0.1, 1, None, [], 350.0, "", "hydroxypinacolone retinoate"),
    ("Tocopherol", "antioxidant", ["Vitamina E"], 0.1, 2, None, [], 45.0, "", "tocopherol"),
    ("Tocopheryl Acetate", "antioxidant", [], 0.1, 2, None, [], 35.0, "", "tocopheryl acetate"),
    ("Tocopheryl Succinate", "antioxidant", [], 0.1, 1, None, [], 55.0, "", "tocopheryl succinate"),
    # antioxidants / plant actives
    ("Resveratrol", "antioxidant", [], 0.1, 1, None, [], 150.0, "", "resveratrol"),
    ("Phloretin", "antioxidant", [], 0.2, 2, (3.0, 5.0), [], 200.0, "", "phloretin"),
    ("Bakuchiol", "active", [], 0.5, 1.5, None, [], 400.0, "Alternativa retinol-like de origem vegetal.", "bakuchiol"),
    ("Caffeine", "active", [], 0.1, 3, None, [], 15.0, "", "caffeine"),
    ("Ubiquinone", "antioxidant", ["Coenzyme Q10"], 0.1, 1, None, [], 300.0, "", "ubiquinone"),
    ("Allantoin", "active", [], 0.2, 2, None, [], 8.0, "Soothing.", "allantoin"),
    ("Bisabolol", "active", ["alpha-Bisabolol"], 0.1, 1, None, [], 90.0, "", "bisabolol"),
    ("Arbutin", "active", ["beta-Arbutin"], 1, 2, (5.0, 7.0), [], 90.0, "Limite UE 2% para rosto.", "arbutin"),
    ("Deoxyarbutin", "active", [], 0.1, 0.5, None, [], 500.0, "", "deoxyarbutin"),
    ("Glabridin", "active", [], 0.05, 0.5, None, [], 800.0, "De licorice.", "glabridin"),
    ("Asiaticoside", "active", [], 0.05, 0.5, None, [], 250.0, "De Centella asiatica.", "asiaticoside"),
    ("Madecassoside", "active", [], 0.05, 0.5, None, [], 300.0, "", "madecassoside"),
    ("Ergothioneine", "antioxidant", [], 0.1, 0.5, None, [], 600.0, "", "ergothioneine"),
    ("Adenosine", "active", [], 0.05, 0.5, None, [], 120.0, "", "adenosine"),
    ("N-Acetyl Glucosamine", "active", [], 1, 5, None, [], 40.0, "", "N-acetyl-D-glucosamine"),
    ("Trehalose", "humectant", [], 0.5, 5, None, [], 12.0, "", "trehalose"),
    ("Mannitol", "humectant", [], 0.5, 3, None, [], 10.0, "", "mannitol"),
    ("Sodium PCA", "humectant", [], 0.2, 3, None, [], 15.0, "", "sodium pca"),
    ("PCA", "humectant", ["Pyrrolidone Carboxylic Acid"], 0.2, 2, None, [], 18.0, "", "2-pyrrolidone-5-carboxylic acid"),
    ("Cholesterol", "emollient", [], 0.1, 1, None, [], 60.0, "Componente dos lipidos da barreira.", "cholesterol"),
    ("Phytosphingosine", "active", [], 0.05, 0.5, None, [], 500.0, "", "phytosphingosine"),
    ("Sphingosine", "active", [], 0.01, 0.2, None, [], 1200.0, "", "sphingosine"),
    # amino acids
    ("Glycine", "humectant", [], 0.1, 2, None, [], 5.0, "", "glycine"),
    ("Alanine", "humectant", [], 0.1, 2, None, [], 8.0, "", "alanine"),
    ("Arginine", "humectant", ["L-Arginine"], 0.1, 3, None, [], 10.0, "Tambem ajusta pH.", "arginine"),
    ("Serine", "humectant", [], 0.1, 2, None, [], 9.0, "", "serine"),
    ("Threonine", "humectant", [], 0.1, 2, None, [], 12.0, "", "threonine"),
    ("Valine", "humectant", [], 0.1, 2, None, [], 14.0, "", "valine"),
    ("Proline", "humectant", [], 0.1, 2, None, [], 12.0, "", "proline"),
    ("Isoleucine", "humectant", [], 0.1, 2, None, [], 16.0, "", "isoleucine"),
    ("Leucine", "humectant", [], 0.1, 2, None, [], 16.0, "", "leucine"),
    ("Histidine", "humectant", [], 0.1, 1, None, [], 20.0, "", "histidine"),
    ("Phenylalanine", "humectant", [], 0.1, 1, None, [], 18.0, "", "phenylalanine"),
    ("Aspartic Acid", "humectant", [], 0.1, 2, None, [], 10.0, "", "aspartic acid"),
    ("Glutamic Acid", "humectant", [], 0.1, 2, None, [], 11.0, "", "glutamic acid"),
    # preservatives
    ("Phenoxyethanol", "preservative", [], 0.5, 1, None, [], 6.0, "Max 1% (recomendacao SCCS).", "phenoxyethanol"),
    ("Benzyl Alcohol", "preservative", [], 0.5, 1, None, [], 5.0, "Alergeno rotulado se >0.001% leave-on.", "benzyl alcohol"),
    ("Ethylhexylglycerin", "preservative", [], 0.1, 1, None, [], 20.0, "Boost de conservacao.", "ethylhexylglycerin"),
    ("Sodium Benzoate", "preservative", [], 0.2, 0.8, (3.0, 5.5), [], 3.0, "", "sodium benzoate"),
    ("Potassium Sorbate", "preservative", [], 0.05, 0.6, (4.0, 6.5), [], 4.0, "", "potassium sorbate"),
    ("Sodium Dehydroacetate", "preservative", [], 0.05, 0.5, (4.0, 7.0), [], 10.0, "", "sodium dehydroacetate"),
    ("Disodium EDTA", "thickener", [], 0.05, 0.3, None, [], 6.0, "Quelante.", "disodium edta"),
    ("Tetrasodium EDTA", "thickener", [], 0.05, 0.3, None, [], 6.0, "Quelante.", "tetrasodium edta"),
    ("Sodium Phytate", "thickener", [], 0.05, 0.3, None, [], 25.0, "Quelante vegetal.", "sodium phytate"),
    ("Methylparaben", "preservative", [], 0.1, 0.4, None, [], 5.0, "", "methylparaben"),
    ("Ethylparaben", "preservative", [], 0.1, 0.4, None, [], 6.0, "", "ethylparaben"),
    ("Propylparaben", "preservative", [], 0.05, 0.14, None, [], 6.0, "Limite UE 0.14% (soma propil+butil).", "propylparaben"),
    ("Butylparaben", "preservative", [], 0.02, 0.05, None, [], 8.0, "Restrito na UE.", "butylparaben"),
    ("Imidazolidinyl Urea", "preservative", [], 0.2, 0.6, None, [], 7.0, "Doador de formaldeido.", "imidazolidinyl urea"),
    ("DMDM Hydantoin", "preservative", [], 0.1, 0.6, None, [], 8.0, "Doador de formaldeido.", "dmdm hydantoin"),
    ("Methylisothiazolinone", "preservative", ["MIT"], 0.0003, 0.01, None, [], 40.0, "Proibido em leave-on na UE.", "methylisothiazolinone"),
    ("Chlorphenesin", "preservative", [], 0.2, 0.4, None, [], 12.0, "", "chlorphenesin"),
    ("Triclosan", "preservative", [], 0.1, 0.3, None, [], 30.0, "Max 0.3% (EU); uso restrito.", "triclosan"),
    # pH adjusters
    ("Sodium Hydroxide", "other", ["Soda caustica"], 0.01, 2, None, [], 1.0, "Ajustador de pH.", "sodium hydroxide"),
    ("Potassium Hydroxide", "other", [], 0.01, 2, None, [], 1.5, "", "potassium hydroxide"),
    ("Triethanolamine", "other", ["TEA"], 0.1, 2, None, [], 3.0, "", "triethanolamine"),
    ("Aminomethyl Propanol", "other", ["AMP"], 0.05, 1, None, [], 8.0, "", "2-amino-2-methyl-1-propanol"),
    ("Tromethamine", "other", ["Tris", "TRIS"], 0.05, 1, None, [], 12.0, "", "tromethamine"),
    ("Sodium Citrate", "other", [], 0.1, 2, None, [], 3.0, "", "sodium citrate"),
    # UV filters
    ("Ethylhexyl Methoxycinnamate", "uv_filter", ["Octinoxate", "OMC"], 1, 10, None, [], 15.0, "Filtro UVB.", "octinoxate"),
    ("Ethylhexyl Salicylate", "uv_filter", ["Octisalate"], 1, 5, None, [], 12.0, "", "octyl salicylate"),
    ("Homosalate", "uv_filter", [], 1, 7.34, None, [], 14.0, "Limite UE 7.34%.", "homosalate"),
    ("Butyl Methoxydibenzoylmethane", "uv_filter", ["Avobenzone"], 1, 5, None, ["Titanium Dioxide"], 40.0, "Filtro UVA; instavel com metais.", "avobenzone"),
    ("Octocrylene", "uv_filter", [], 1, 10, None, [], 25.0, "Estabiliza avobenzone.", "octocrylene"),
    ("Benzophenone-3", "uv_filter", ["Oxybenzone"], 1, 6, None, [], 20.0, "Restrito em alguns mercados.", "oxybenzone"),
    ("Phenylbenzimidazole Sulfonic Acid", "uv_filter", ["Ensulizole"], 1, 8, None, [], 30.0, "Filtro UVB hidrossoluvel.", "ensulizole"),
    ("Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine", "uv_filter", ["Tinosorb S", "BEMT"], 0.5, 10, None, [], 120.0, "Filtro amplo espectro moderno.", "bemotrizinol"),
    ("Diethylamino Hydroxybenzoyl Hexyl Benzoate", "uv_filter", ["Uvinul A Plus"], 0.5, 10, None, [], 90.0, "Filtro UVA.", "dhhb"),
    ("Ethylhexyl Triazone", "uv_filter", ["Uvinul T150"], 0.5, 5, None, [], 80.0, "Filtro UVB potente.", "ethylhexyl triazone"),
    # surfactants (molecular ones)
    ("Sodium Lauryl Sulfate", "surfactant", ["SLS"], 0.5, 15, None, [], 3.0, "Anionico forte; potencial irritante.", "sodium dodecyl sulfate"),
    ("Cocamidopropyl Betaine", "surfactant", ["CAPB"], 1, 15, None, [], 4.0, "Anfonico, suaviza SLS.", "cocamidopropyl betaine"),
    ("Decyl Glucoside", "surfactant", [], 1, 15, None, [], 6.0, "Nao-ionico suave.", "decyl glucoside"),
    ("Coco-Glucoside", "surfactant", [], 1, 15, None, [], 6.0, "", "coco glucoside"),
    ("Lauryl Glucoside", "surfactant", [], 1, 15, None, [], 6.0, "", "lauryl glucoside"),
    ("Sodium Cocoyl Isethionate", "surfactant", ["SCI"], 2, 30, None, [], 8.0, "", "sodium cocoyl isethionate"),
    ("Sodium Lauroyl Sarcosinate", "surfactant", [], 1, 10, None, [], 9.0, "", "sodium lauroyl sarcosinate"),
    ("Sodium Lauroyl Glutamate", "surfactant", [], 1, 10, None, [], 15.0, "Aminoacido, suave.", "sodium lauroyl glutamate"),
    ("Disodium Laureth Sulfosuccinate", "surfactant", [], 1, 10, None, [], 7.0, "", "sodium laureth sulfosuccinate"),
    ("Lauramine Oxide", "surfactant", ["Cocamidopropylamine Oxide"], 0.5, 8, None, [], 8.0, "", "lauramine oxide"),
    # fatty alcohols / esters / emollients
    ("Cetyl Alcohol", "emollient", [], 1, 6, None, [], 5.0, "Alcool graxo: nao resseca.", "1-hexadecanol"),
    ("Stearyl Alcohol", "emollient", [], 1, 6, None, [], 5.0, "", "1-octadecanol"),
    ("Behenyl Alcohol", "emollient", [], 0.5, 5, None, [], 8.0, "", "1-docosanol"),
    ("Lauryl Alcohol", "emollient", [], 0.5, 3, None, [], 6.0, "", "1-dodecanol"),
    ("Myristyl Alcohol", "emollient", [], 0.5, 4, None, [], 6.0, "", "1-tetradecanol"),
    ("Arachidyl Alcohol", "emollient", [], 0.5, 3, None, [], 9.0, "", "1-eicosanol"),
    ("Glyceryl Stearate", "emulsifier", [], 1, 8, None, [], 6.0, "Emulsionante nao-ionico.", "glyceryl stearate"),
    ("Glyceryl Oleate", "emulsifier", [], 0.5, 4, None, [], 8.0, "", "glyceryl oleate"),
    ("Cetyl Palmitate", "emollient", [], 0.5, 5, None, [], 9.0, "", "cetyl palmitate"),
    ("Myristyl Myristate", "emollient", [], 0.5, 5, None, [], 9.0, "", "myristyl myristate"),
    ("Isopropyl Myristate", "emollient", [], 0.5, 10, None, [], 6.0, "", "isopropyl myristate"),
    ("Isopropyl Palmitate", "emollient", [], 0.5, 10, None, [], 6.0, "", "isopropyl palmitate"),
    ("Cetearyl Ethylhexanoate", "emollient", [], 1, 10, None, [], 8.0, "", "cetearyl ethylhexanoate"),
    ("Stearic Acid", "emulsifier", [], 0.5, 8, None, [], 4.0, "", "stearic acid"),
    ("Palmitic Acid", "emulsifier", [], 0.5, 5, None, [], 4.0, "", "palmitic acid"),
    ("Myristic Acid", "surfactant", [], 0.5, 5, None, [], 5.0, "", "myristic acid"),
    ("Lauric Acid", "surfactant", [], 0.5, 5, None, [], 5.0, "", "lauric acid"),
    ("Oleic Acid", "emollient", [], 0.5, 5, None, [], 5.0, "", "oleic acid"),
    ("Linoleic Acid", "emollient", [], 0.1, 2, None, [], 8.0, "", "linoleic acid"),
    ("Squalane", "emollient", [], 1, 20, None, [], 30.0, "Emoliente oclusivo leve.", "squalane"),
    ("Squalene", "emollient", [], 0.5, 5, None, [], 40.0, "Versao insaturada, menos estavel.", "squalene"),
    ("Isododecane", "emollient", [], 1, 30, None, [], 10.0, "Volatil.", "isododecane"),
    ("Isohexadecane", "emollient", [], 1, 20, None, [], 10.0, "", "isohexadecane"),
    ("Cyclopentasiloxane", "emollient", ["D5"], 1, 30, None, [], 12.0, "Silicone volatil; restricoes ambientais.", "cyclopentasiloxane"),
    ("Cyclohexasiloxane", "emollient", ["D6"], 1, 20, None, [], 12.0, "", "cyclohexasiloxane"),
    ("Sorbitan Olivate", "emulsifier", [], 1, 5, None, [], 20.0, "", "sorbitan oleate"),
    ("Cetearyl Olivate", "emulsifier", [], 1, 5, None, [], 20.0, "", "sorbitan, triester with olive oil fatty acids"),
    ("Zinc PCA", "active", [], 0.2, 2, None, [], 40.0, "Controle de sebo.", "zinc pca"),
    ("Piroctone Olamine", "active", [], 0.05, 1, None, [], 60.0, "Antidandruff.", "piroctone olamine"),
    ("Climbazole", "active", [], 0.05, 0.5, None, [], 90.0, "", "climbazole"),
    ("Zinc Pyrithione", "preservative", [], 0.1, 1, None, [], 45.0, "Max 1% shampoo (EU); restricoes recentes.", "zinc pyrithione"),
    ("Benzoyl Peroxide", "active", [], 2.5, 10, None, ["Retinol", "Ascorbic Acid"], 20.0, "Oxidante forte; incompativel com retinoides.", "benzoyl peroxide"),
    # fragrance molecules (allergens)
    ("Limonene", "fragrance", [], 0.01, 1, None, [], 10.0, "Alergeno rotulado.", "limonene"),
    ("Linalool", "fragrance", [], 0.01, 1, None, [], 12.0, "Alergeno rotulado.", "linalool"),
    ("Citral", "fragrance", [], 0.005, 0.5, None, [], 15.0, "Alergeno rotulado.", "citral"),
    ("Geraniol", "fragrance", [], 0.005, 0.5, None, [], 15.0, "Alergeno rotulado.", "geraniol"),
    ("Citronellol", "fragrance", [], 0.005, 0.5, None, [], 14.0, "Alergeno rotulado.", "citronellol"),
    ("Eugenol", "fragrance", [], 0.005, 0.5, None, [], 16.0, "Alergeno rotulado.", "eugenol"),
    ("Coumarin", "fragrance", [], 0.005, 0.3, None, [], 20.0, "Alergeno rotulado.", "coumarin"),
    ("Benzyl Benzoate", "fragrance", [], 0.01, 1, None, [], 10.0, "Alergeno rotulado.", "benzyl benzoate"),
    ("Benzyl Salicylate", "fragrance", [], 0.01, 1, None, [], 10.0, "Alergeno rotulado.", "benzyl salicylate"),
    ("Menthol", "fragrance", [], 0.1, 2, None, [], 12.0, "Sensacao fria.", "menthol"),
    ("Camphor", "fragrance", [], 0.1, 1, None, [], 12.0, "", "camphor"),
    # restricted (for COSING demo)
    ("Hydroquinone", "active", [], 0, 0, None, [], 25.0, "Proibido em cosmeticos (EU); uso dermatologico controlado.", "hydroquinone"),
    ("Resorcinol", "active", [], 0, 5, None, [], 20.0, "Max 5% somente em produtos capilares (EU).", "resorcinol"),
]

# (inci, category, synonyms, note) — mixtures, polymers, extracts, particles, peptides.
X = [
    ("Dimethicone", "polymer", ["Silicone linear"], "Polimero; sem SMILES unico."),
    ("Cetearyl Alcohol", "emollient", ["Alcool cetoestearilico"], "Mistura de alcoois graxos."),
    ("Ceteareth-20", "emulsifier", [], "Etoxilado (mistura de oligomeros)."),
    ("Steareth-21", "emulsifier", [], "Etoxilado."),
    ("PEG-100 Stearate", "emulsifier", [], "Etoxilado."),
    ("Polysorbate 20", "surfactant", [], "Mistura de esteres."),
    ("Polysorbate 80", "surfactant", [], "Mistura de esteres."),
    ("Caprylic/Capric Triglyceride", "emollient", ["Triglicerideo de cadeia media"], "Mistura de triglicerideos."),
    ("Mineral Oil", "emollient", ["Paraffinum Liquidum"], "Mistura de hidrocarbonetos."),
    ("Petrolatum", "emollient", ["Vaselina"], "Mistura de hidrocarbonetos."),
    ("Cera Alba", "emollient", ["Beeswax", "Cera de abelha"], "Mistura natural."),
    ("Butyrospermum Parkii Butter", "emollient", ["Shea Butter"], "Mistura de triglicerideos."),
    ("Theobroma Cacao Seed Butter", "emollient", ["Cocoa Butter"], "Mistura de triglicerideos."),
    ("Cocos Nucifera Oil", "oil", ["Coconut Oil"], "Oleaginosa."),
    ("Simmondsia Chinensis Seed Oil", "oil", ["Jojoba Oil"], "Cera liquida."),
    ("Vitis Vinifera Seed Oil", "oil", ["Grape Seed Oil"], "Oleaginosa."),
    ("Prunus Amygdalus Dulcis Oil", "oil", ["Sweet Almond Oil"], "Oleaginosa."),
    ("Olea Europaea Fruit Oil", "oil", ["Olive Oil"], "Oleaginosa."),
    ("Argania Spinosa Kernel Oil", "oil", ["Argan Oil"], "Oleaginosa."),
    ("Persea Gratissima Oil", "oil", ["Avocado Oil"], "Oleaginosa."),
    ("Ricinus Communis Seed Oil", "oil", ["Castor Oil"], "Oleaginosa."),
    ("Helianthus Annuus Seed Oil", "oil", ["Sunflower Oil"], "Oleaginosa."),
    ("Macadamia Ternifolia Seed Oil", "oil", ["Macadamia Oil"], "Oleaginosa."),
    ("Rosa Canina Fruit Oil", "oil", ["Rosehip Oil"], "Oleaginosa."),
    ("Oenothera Biennis Oil", "oil", ["Evening Primrose Oil"], "Oleaginosa."),
    ("Ribes Nigrum Seed Oil", "oil", ["Black Currant Oil"], "Oleaginosa."),
    ("Linum Usitatissimum Seed Oil", "oil", ["Flaxseed Oil"], "Oleaginosa."),
    ("Punica Granatum Seed Oil", "oil", ["Pomegranate Oil"], "Oleaginosa."),
    ("Moringa Oleifera Seed Oil", "oil", ["Moringa Oil"], "Oleaginosa."),
    ("Adansonia Digitata Seed Oil", "oil", ["Baobab Oil"], "Oleaginosa."),
    ("Sclerocarya Birrea Seed Oil", "oil", ["Marula Oil"], "Oleaginosa."),
    ("Opuntia Ficus-Indica Seed Oil", "oil", ["Prickly Pear Oil"], "Oleaginosa."),
    ("Corylus Avellana Seed Oil", "oil", ["Hazelnut Oil"], "Oleaginosa."),
    ("Sesamum Indicum Seed Oil", "oil", ["Sesame Oil"], "Oleaginosa."),
    ("Brassica Campestris Seed Oil", "oil", ["Canola Oil"], "Oleaginosa."),
    ("Carthamus Tinctorius Seed Oil", "oil", ["Safflower Oil"], "Oleaginosa."),
    ("Glycine Soja Oil", "oil", ["Soybean Oil"], "Oleaginosa."),
    ("Zea Mays Oil", "oil", ["Corn Oil"], "Oleaginosa."),
    ("Elaeis Guineensis Oil", "oil", ["Palm Oil"], "Oleaginosa."),
    ("Cocos Nucifera Butter", "emollient", [], "Mistura."),
    ("Mangifera Indica Seed Butter", "emollient", ["Mango Butter"], "Mistura."),
    ("Astrocaryum Murumuru Seed Butter", "emollient", ["Murumuru Butter"], "Mistura."),
    ("Astrocaryum Vulgare Kernel Oil", "emollient", ["Tucuma Oil"], "Mistura."),
    ("Bertholletia Excelsa Seed Oil", "oil", ["Brazil Nut Oil"], "Mistura."),
    ("Aloe Barbadensis Leaf Juice", "extract", ["Aloe Vera"], "Extrato vegetal."),
    ("Aloe Barbadensis Leaf Extract", "extract", [], "Extrato vegetal."),
    ("Camellia Sinensis Leaf Extract", "extract", ["Green Tea Extract"], "Extrato rico em polifenois."),
    ("Centella Asiatica Extract", "extract", ["Cica"], "Extrato vegetal."),
    ("Centella Asiatica Leaf Water", "extract", [], "Hidrolato."),
    ("Glycyrrhiza Glabra Root Extract", "extract", ["Licorice Extract"], "Extrato vegetal."),
    ("Scutellaria Baicalensis Root Extract", "extract", ["Baicalin source"], "Extrato vegetal."),
    ("Chamomilla Recutita Flower Extract", "extract", ["Matricaria"], "Extrato vegetal."),
    ("Calendula Officinalis Flower Extract", "extract", [], "Extrato vegetal."),
    ("Hamamelis Virginiana Water", "extract", ["Witch Hazel"], "Hidrolato."),
    ("Rosa Damascena Flower Water", "extract", ["Rose Water"], "Hidrolato."),
    ("Lavandula Angustifolia Flower Water", "extract", [], "Hidrolato."),
    ("Melaleuca Alternifolia Leaf Oil", "fragrance", ["Tea Tree Oil"], "Oleo essencial."),
    ("Lavandula Angustifolia Oil", "fragrance", ["Lavender Oil"], "Oleo essencial."),
    ("Citrus Limon Peel Oil", "fragrance", ["Lemon Oil"], "Oleo essencial."),
    ("Citrus Aurantium Dulcis Peel Oil", "fragrance", ["Orange Oil"], "Oleo essencial."),
    ("Eucalyptus Globulus Leaf Oil", "fragrance", [], "Oleo essencial."),
    ("Mentha Piperita Oil", "fragrance", ["Peppermint Oil"], "Oleo essencial."),
    ("Rosmarinus Officinalis Leaf Oil", "fragrance", ["Rosemary Oil"], "Oleo essencial."),
    ("Cananga Odorata Flower Oil", "fragrance", ["Ylang Ylang"], "Oleo essencial."),
    ("Boswellia Serrata Oil", "fragrance", ["Frankincense"], "Oleo essencial."),
    ("Pogostemon Cablin Oil", "fragrance", ["Patchouli"], "Oleo essencial."),
    ("Parfum", "fragrance", ["Fragrance", "Aroma"], "Mistura proprietaria."),
    ("Titanium Dioxide", "colorant", ["CI 77891"], "Particula inorganica."),
    ("Zinc Oxide", "uv_filter", ["CI 77947"], "Particula inorganica."),
    ("Iron Oxides", "colorant", ["CI 77491", "CI 77492", "CI 77499"], "Particula inorganica."),
    ("Mica", "colorant", [], "Mineral."),
    ("CI 15850", "colorant", ["Red 7"], "Corante."),
    ("CI 77491", "colorant", ["Red Iron Oxide"], "Particula inorganica."),
    ("CI 77492", "colorant", ["Yellow Iron Oxide"], "Particula inorganica."),
    ("CI 77499", "colorant", ["Black Iron Oxide"], "Particula inorganica."),
    ("CI 77891", "colorant", [], "Particula inorganica."),
    ("Sodium Hyaluronate", "humectant", ["Hialuronato de sodio"], "Polimero; massa molecular variavel."),
    ("Hydrolyzed Hyaluronic Acid", "humectant", [], "Polimero hidrolisado."),
    ("Sodium Hyaluronate Crosspolymer", "humectant", [], "Polimero reticulado."),
    ("Hydrolyzed Collagen", "active", ["Colageno hidrolisado"], "Proteina hidrolisada."),
    ("Soluble Collagen", "active", [], "Proteina."),
    ("Hydrolyzed Elastin", "active", [], "Proteina hidrolisada."),
    ("Hydrolyzed Keratin", "active", ["Queratina hidrolisada"], "Proteina hidrolisada."),
    ("Hydrolyzed Silk", "active", ["Sericin"], "Proteina hidrolisada."),
    ("Hydrolyzed Rice Protein", "active", [], "Proteina hidrolisada."),
    ("Hydrolyzed Wheat Protein", "active", [], "Proteina hidrolisada."),
    ("Hydrolyzed Soy Protein", "active", [], "Proteina hidrolisada."),
    ("Palmitoyl Tripeptide-1", "active", ["Matrixyl parte"], "Peptideo."),
    ("Palmitoyl Tetrapeptide-7", "active", [], "Peptideo."),
    ("Palmitoyl Pentapeptide-4", "active", ["Matrixyl"], "Peptideo."),
    ("Acetyl Hexapeptide-8", "active", ["Argireline"], "Peptideo."),
    ("Copper Tripeptide-1", "active", ["GHK-Cu"], "Peptideo quelado."),
    ("Tripeptide-1", "active", ["GHK"], "Peptideo."),
    ("Dipeptide Diaminobutyroyl Benzylamide Diacetate", "active", ["Syn-Ake"], "Peptideo."),
    ("Ceramide NP", "active", ["Ceramide 3"], "Mistura de cadeias."),
    ("Ceramide AP", "active", [], "Mistura de cadeias."),
    ("Ceramide EOP", "active", [], "Mistura de cadeias."),
    ("Ceramide EOS", "active", [], "Mistura de cadeias."),
    ("Cocos Nucifera (Coconut) Fruit Extract", "extract", [], "Extrato."),
    ("Xanthan Gum", "thickener", ["Goma xantana"], "Polissacarideo."),
    ("Sclerotium Gum", "thickener", [], "Polissacarideo."),
    ("Acacia Senegal Gum", "thickener", [], "Polissacarideo."),
    ("Agar", "thickener", [], "Polissacarideo."),
    ("Carrageenan", "thickener", ["Chondrus Crispus Extract"], "Polissacarideo."),
    ("Cellulose Gum", "thickener", ["CMC"], "Polimero."),
    ("Hydroxyethylcellulose", "thickener", ["HEC"], "Polimero."),
    ("Hydroxypropyl Methylcellulose", "thickener", ["HPMC"], "Polimero."),
    ("Carbomer", "thickener", ["Carbopol"], "Polimero acrilico."),
    ("Acrylates/C10-30 Alkyl Acrylate Crosspolymer", "thickener", [], "Polimero."),
    ("Polyacrylate Crosspolymer-6", "thickener", [], "Polimero."),
    ("Ammonium Acryloyldimethyltaurate/VP Copolymer", "thickener", [], "Polimero."),
    ("Sodium Polyacrylate", "thickener", [], "Polimero."),
    ("Polyquaternium-10", "thickener", [], "Polimero catinico."),
    ("Polyquaternium-7", "thickener", [], "Polimero catinico."),
    ("Guar Hydroxypropyltrimonium Chloride", "thickener", [], "Polimero catinico."),
    ("Starch", "thickener", ["Amido"], "Polimero natural."),
    ("Talc", "other", [], "Mineral."),
    ("Bentonite", "thickener", [], "Argila."),
    ("Kaolin", "thickener", ["Argila branca"], "Argila."),
    ("Montmorillonite", "thickener", [], "Argila."),
    ("Charcoal Powder", "other", ["Carvao ativado"], "Particula."),
    ("Sodium Chloride", "other", ["Sal"], "Sal inorganico."),
    ("Magnesium Sulfate", "other", ["Sal de Epsom"], "Sal inorganico."),
    ("Calcium Pantothenate", "active", ["Vit B5 estavel"], "Sal."),
    ("Zinc Gluconate", "active", [], "Sal."),
    ("Copper Gluconate", "active", [], "Sal."),
    ("Magnesium Ascorbyl Phosphate", "antioxidant", ["MAP"], "Sal de vit C."),
    ("Sodium Metabisulfite", "antioxidant", [], "Redutor."),
    ("Sodium Sulfite", "antioxidant", [], "Redutor."),
    ("Alcohol Denat.", "solvent", ["Alcool desnaturado"], "Mistura com denaturante."),
    ("C12-15 Alkyl Benzoate", "emollient", [], "Mistura de esteres."),
    ("Trideceth-6", "emulsifier", [], "Etoxilado."),
    ("Laureth-23", "surfactant", [], "Etoxilado."),
    ("Laureth-4", "surfactant", [], "Etoxilado."),
    ("Cetearyl Glucoside", "emulsifier", [], "Mistura."),
    ("Arachidyl Glucoside", "emulsifier", [], "Mistura."),
    ("Sorbitan Stearate", "emulsifier", [], "Ester."),
    ("Sorbitan Laurate", "emulsifier", [], "Ester."),
    ("Sucrose Stearate", "emulsifier", [], "Ester."),
    ("Sucrose Polystearate", "emulsifier", [], "Mistura de esteres."),
    ("Polyglyceryl-3 Methylglucose Distearate", "emulsifier", [], "Mistura."),
    ("Polyglyceryl-10 Laurate", "emulsifier", [], "Mistura."),
    ("Cetearyl Methicone", "polymer", [], "Silicone."),
    ("Phenyl Trimethicone", "polymer", [], "Silicone."),
    ("Amodimethicone", "polymer", [], "Silicone catinico."),
    ("Trimethylsiloxysilicate", "polymer", [], "Silicone resinoso."),
    ("Lauryl Methacrylate/Glycol Dimethacrylate Crosspolymer", "polymer", [], "Polimero."),
    ("Bis-PEG-18 Methyl Ether Dimethyl Silane", "polymer", [], "Silicone."),
    ("PEG-40 Hydrogenated Castor Oil", "solubilizer", [], "Etoxilado."),
    ("PEG-12 Dimethicone", "polymer", [], "Silicone."),
    ("Sodium Cocoyl Apple Amino Acids", "surfactant", [], "Mistura."),
    ("Sodium Methyl Cocoyl Taurate", "surfactant", [], "Mistura."),
    ("Sodium Lauroyl Methyl Isethionate", "surfactant", [], "Mistura."),
    ("Sodium Lauroyl Oat Amino Acids", "surfactant", [], "Mistura."),
    ("Cocamidopropyl Hydroxysultaine", "surfactant", [], "Mistura."),
    ("Ammonium Lauryl Sulfate", "surfactant", ["ALS"], "Mistura de cadeias."),
    ("Sodium Laureth Sulfate", "surfactant", ["SLES"], "Etoxilado (mistura)."),
    ("Willow Bark Extract", "extract", ["Salix Alba Bark Extract"], "Fonte natural de salicilatos."),
    ("Panax Ginseng Root Extract", "extract", [], "Extrato."),
    ("Ectoin", "active", ["Ectoine"], "Molecula protetora."),
    ("Beta-Glucan", "active", ["Beta-glucano"], "Polissacarideo."),
    ("Fucose", "humectant", [], "Acucar."),
    ("Galactose", "humectant", [], "Acucar."),
    ("Glucose", "humectant", ["Dextrose"], "Acucar."),
    ("Fructose", "humectant", [], "Acucar."),
    ("Sucrose", "humectant", ["Sacarose"], "Acucar."),
    ("Honey Extract", "humectant", ["Mel"], "Extrato."),
    ("Propolis Extract", "active", [], "Extrato."),
    ("Snail Secretion Filtrate", "active", ["Baba de caracol"], "Filtrado biologico."),
    ("Colostrum", "active", [], "Biologico."),
    ("Sodium Lactate", "humectant", [], "Sal do lactato."),
    ("Potassium Lactate", "humectant", [], "Sal do lactato."),
    ("Ammonium Lactate", "humectant", [], "Sal do lactato."),
    ("Sodium Gluconate", "chelator", [], "Quelante."),
    ("Sodium Benzoate/K sorbate", "preservative", [], "Blenda comercial."),
    ("Tocopherol Acetate blend", "antioxidant", [], "Blenda."),
    ("Ascorbyl Palmitate", "antioxidant", [], "Ester lipofilico."),
    ("Tetrahexyldecyl Ascorbate", "antioxidant", [], "Sinonimo comercial."),
    ("Hydrogenated Lecithin", "emulsifier", ["Fosfolipidios"], "Mistura de fosfolipidios."),
    ("Lecithin", "emulsifier", [], "Mistura de fosfolipidios."),
    ("Sphingolipids", "active", [], "Mistura."),
    ("Phytosterols", "emollient", ["Beta-sitosterol"], "Mistura de esterois."),
    ("Beta-Sitosterol", "emollient", [], "Esterol."),
    ("Uric Acid", "antioxidant", [], "Molecula."),
    ("Taurine", "active", [], "Aminoacido."),
    ("Carnitine", "active", ["L-Carnitine"], "Aminoacido."),
    ("Acetyl Carnitine HCl", "active", [], "Sal."),
    ("Creatine", "active", [], "Molecula."),
    ("Pyridoxine HCl", "active", ["Vit B6"], "Sal."),
    ("Biotin", "active", ["Vit B7"], "Vitamina."),
    ("Folic Acid", "active", ["Vit B9"], "Vitamina."),
    ("Thiamine HCl", "active", ["Vit B1"], "Sal."),
    ("Riboflavin", "active", ["Vit B2"], "Vitamina."),
    ("Cyanocobalamin", "active", ["Vit B12"], "Vitamina."),
    ("Retinyl Propionate", "active", [], "Derivado de retinol."),
    ("Beta-Carotene", "colorant", ["CI 40800"], "Carotenoide."),
    ("Lycopene", "antioxidant", [], "Carotenoide."),
    ("Lutein", "antioxidant", [], "Carotenoide."),
    ("Zeaxanthin", "antioxidant", [], "Carotenoide."),
    ("Astaxanthin", "antioxidant", [], "Carotenoide."),
    ("Coconut Alkanes", "emollient", [], "Mistura."),
    ("Coco-Caprylate", "emollient", [], "Mistura."),
    ("Coco-Caprylate/Caprate", "emollient", [], "Mistura."),
    ("Heptyl Undecylenate", "emollient", [], "Ester."),
    ("Ethyl Oleate", "emollient", [], "Ester."),
    ("Ethyl Linoleate", "emollient", [], "Ester."),
    ("Oleyl Alcohol", "emollient", [], "Alcool insaturado."),
    ("Hexyldecanol", "emollient", [], "Alcool."),
    ("Hexyldecanol", "emollient", [], "Alcool."),
    ("Neopentyl Glycol Diheptanoate", "emollient", [], "Ester."),
    ("Isododecane blend", "emollient", [], "Mistura de isomeros."),
    ("Hydrogenated Polyisobutene", "emollient", [], "Polimero."),
    ("Polyisobutene", "emollient", [], "Polimero."),
    ("Polyethylene", "polymer", [], "Polimero."),
    ("Silica", "thickener", ["Silica dimethyl silylate"], "Mineral."),
    ("Dimethicone/Vinyl Dimethicone Crosspolymer", "polymer", [], "Silicone reticulado."),
    ("Sodium Polyacryloyldimethyl Taurate", "thickener", [], "Polimero."),
    ("Maltodextrin", "other", [], "Polissacarideo."),
    ("Cyclodextrin", "other", ["Beta-Cyclodextrin"], "Oligossacarideo."),
    ("Serenoa Serrulata Fruit Extract", "extract", ["Saw Palmetto"], "Extrato."),
    ("Equisetum Arvense Extract", "extract", ["Horsetail"], "Extrato."),
    ("Urtica Dioica Extract", "extract", ["Nettle"], "Extrato."),
    ("Pisum Sativum Sprout Extract", "extract", [], "Extrato."),
    ("Kigelia Africana Fruit Extract", "extract", [], "Extrato."),
    ("Quillaja Saponaria Bark Extract", "extract", [], "Extrato saponinico."),
    ("Terminalia Ferdinandiana Extract", "extract", ["Kakadu Plum"], "Extrato."),
    ("Haematococcus Pluvialis Extract", "antioxidant", ["Astaxantina"], "Extrato."),
    ("Tetrasodium Glutamate Diacetate", "chelator", ["GLDA"], "Quelante biodegradavel."),
    ("Sodium Gluconate", "chelator", [], "Quelante."),
    ("Phenoxyethanol/Ethylhexylglycerin", "preservative", [], "Blenda comercial."),
    ("Potassium Sorbate/Sodium Benzoate", "preservative", [], "Blenda comercial."),
]

HSP_OVERRIDES = {
    "Water": {"d": 15.6, "p": 16.0, "h": 42.3, "note": "Valores de literatura (Hansen)."},
    "Glycerin": {"d": 17.4, "p": 12.0, "h": 29.3, "note": "Valores de literatura (Hansen)."},
    "Alcohol": {"d": 15.8, "p": 8.8, "h": 19.4, "note": "Valores de literatura (Hansen)."},
    "Dimethicone": {"d": 15.9, "p": 0.4, "h": 4.0, "note": "Aproximacao de literatura para PDMS."},
    "Squalane": {"d": 16.0, "p": 0.5, "h": 2.0, "note": "Aproximacao de literatura."},
    "Propylene Glycol": {"d": 16.4, "p": 11.4, "h": 22.5, "note": "Valores de literatura (Hansen)."},
}


def pubchem_smiles(query: str) -> dict | None:
    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        + urllib.parse.quote(query)
        + "/property/ConnectivitySMILES,MolecularFormula/JSON"
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=15) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            props = payload["PropertyTable"]["Properties"][0]
            smiles = props.get("ConnectivitySMILES") or props.get("SMILES")
            if smiles:
                return {"smiles": smiles, "formula": props.get("MolecularFormula")}
            return None
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return None


def main() -> None:
    ingredients: list[dict] = []
    misses: list[str] = []

    for inci, category, syn, pmin, pmax, ph, inc, cost, note, query in M:
        hit = pubchem_smiles(query) if query else None
        smiles = None
        formula = None
        if hit:
            if Chem.MolFromSmiles(hit["smiles"]) is not None:
                smiles = hit["smiles"]
                formula = hit["formula"]
            else:
                misses.append(inci)
        else:
            misses.append(inci)
        entry = {
            "inci": inci,
            "canonical_name": inci,
            "synonyms": syn,
            "smiles": smiles,
            "category": category,
            "typical_use_pct_min": pmin,
            "typical_use_pct_max": pmax,
            "ph_stability_range": list(ph) if ph else None,
            "incompatibilities": inc,
            "cost_per_kg": cost,
            "notes": (note + (f" Formula PubChem: {formula}." if formula else "")).strip(),
            "source": "curated" if smiles else "mixture_or_polymer",
        }
        if inci in HSP_OVERRIDES:
            entry["hsp"] = {k: HSP_OVERRIDES[inci][k] for k in ("d", "p", "h")}
            entry["notes"] = (entry["notes"] + " " + HSP_OVERRIDES[inci]["note"]).strip()
        ingredients.append(entry)
        time.sleep(0.25)

    for inci, category, syn, note in X:
        ingredients.append(
            {
                "inci": inci,
                "canonical_name": inci,
                "synonyms": syn,
                "smiles": None,
                "category": category,
                "typical_use_pct_min": 0.0,
                "typical_use_pct_max": 100.0,
                "ph_stability_range": None,
                "incompatibilities": [],
                "cost_per_kg": None,
                "notes": note + " Sem SMILES unico (mistura, polimero, particula ou extrato); resolva via PubChem/CAS quando necessario.",
                "source": "mixture_or_polymer",
            }
        )

    out = {
        "version": "2026.02.1",
        "source_policy": (
            "Curada manualmente; SMILES das moleculas puras verificados contra "
            "PubChem (ConnectivitySMILES) e RDKit. Misturas, polimeros, particulas "
            "e extratos ficam com smiles null por honestidade de dados."
        ),
        "count": len(ingredients),
        "ingredients": ingredients,
    }
    target = Path(__file__).resolve().parents[1] / "core/src/xenoblx/data/ingredients.yaml"
    target.write_text(
        yaml.safe_dump(out, sort_keys=False, allow_unicode=True, width=110),
        encoding="utf-8",
    )
    print(f" ingredients: {len(ingredients)} (molecular: {sum(1 for i in ingredients if i['smiles'])})")
    print(f" misses (sem smiles): {len(misses)}")
    for m in misses:
        print("   -", m)


if __name__ == "__main__":
    main()
