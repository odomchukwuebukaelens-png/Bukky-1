# film segments: name -> (reel, start_s, end_s, description). Reels: /dev/shm/fdr_src/<reel>.mp4 (archive.org, PD/CC0 US Gov)
SEG = {
 # crimea45 = gov.fdr.108 (colour, US Army Signal Corps / Navy) - Crimea & Middle East trip + "The President's Historic Trip to North Africa"
 "c_saki_honor": ("crimea45", 313, 349, "Soviet honour guard at Saki airfield, Crimea, Feb 1945"),
 "c_saki_band":  ("crimea45", 350, 366, "Soviet band and officers at Saki"),
 "c_snow":       ("crimea45", 379, 400, "snowy road from Saki to Yalta"),
 "c_livadia":    ("crimea45", 432.5, 445.3, "Livadia palace exterior"),
 "c_livadia2":   ("crimea45", 463, 482, "Livadia palace walls and garden"),
 "c_coast":      ("crimea45", 493, 505, "Yalta coast and mountains"),
 "c_bigthree":   ("crimea45", 690, 707.3, "Big Three seated in Livadia courtyard (colour)"),
 "c_bitterlake": ("crimea45", 803.1, 825.0, "Great Bitter Lake, Egypt, from the air/shore"),
 "c_saud_arrive":("crimea45", 901, 946, "Saudi royal party on US destroyer deck"),
 "c_saud_board": ("crimea45", 954.4, 977.3, "King's party comes aboard USS Quincy"),
 "c_saud_deck":  ("crimea45", 1008, 1060, "Saudi party and US officers on Quincy deck"),
 "c_fdr_saud":   ("crimea45", 1290, 1330, "Roosevelt with King Ibn Saud on Quincy deck (colour)"),
 "c_quincy":     ("crimea45", 1381, 1398, "USS Quincy at anchor"),
 "c_alex":       ("crimea45", 1453, 1470, "Alexandria harbour"),
 "c_anfa_view":  ("crimea45", 1681, 1700, "Casablanca/Anfa panorama, Jan 1943"),
 "c_anfa_villas":("crimea45", 1729, 1764, "Anfa villas, Casablanca conference compound"),
 "c_anfa_hotel": ("crimea45", 1765, 1786, "Anfa hotel building"),
 "c_fdr_car":    ("crimea45", 1831, 1846, "Roosevelt in car with US general, Morocco"),
 "c_review":     ("crimea45", 1885, 1945, "Roosevelt in jeep reviewing US troops, Morocco"),
 "c_review2":    ("crimea45", 1951, 2010, "troops and jeeps on review; Roosevelt seated in jeep"),
 "c_troops":     ("crimea45", 2017, 2060, "US troops march past"),
 "c_tanks":      ("crimea45", 2161, 2200, "US tanks and half-tracks on review"),
 "c_fdr_lunch":  ("crimea45", 2203, 2231, "Roosevelt eating with troops in the field"),
 "c_chiefs":     ("crimea45", 2256, 2301, "Combined Chiefs of Staff seated, Casablanca"),
 "c_fdr_close":  ("crimea45", 2310.8, 2321.4, "Roosevelt close-up with officer, Casablanca"),
 "c_fdr_close2": ("crimea45", 2447, 2459, "Roosevelt close-up, Casablanca"),
 "c_fdr_church": ("crimea45", 2545, 2591, "Roosevelt and Churchill seated, press meeting, Casablanca"),
 "c_fdr_church2":("crimea45", 2592, 2606.3, "Roosevelt and Churchill close"),
 # yalta45 = 111-ADC-9701 (US Army, b/w)
 "y_table":      ("yalta45", 25, 62, "conference table at Livadia, Yalta"),
 "y_stalin":     ("yalta45", 120, 139, "Stalin with Molotov, Yalta"),
 "y_bigthree":   ("yalta45", 168, 210, "Churchill, Roosevelt, Stalin seated, Yalta"),
 "y_group":      ("yalta45", 234, 300, "Big Three with advisers standing behind, Yalta"),
 "y_palace":     ("yalta45", 337, 372, "Livadia courtyard and lions"),
 # suez45 = 111-ADC-3372 (US Army, b/w)
 "s_saud":       ("suez45", 240.6, 251.8, "Saudi delegation aboard Quincy"),
 "s_saud2":      ("suez45", 278, 294.4, "Saudi party seated on deck"),
 "s_king":       ("suez45", 402, 440, "King Ibn Saud seated aboard Quincy"),
 # mideast45 = gov.archives.arc.39051 (United News roll 144, OWI)
 "m_saud":       ("mideast45", 73, 120, "Ibn Saud and party aboard Quincy (United News)"),
 "m_fdr_saud":   ("mideast45", 143, 162, "Roosevelt talks with Ibn Saud (United News)"),
 # inaug33 = gov.fdr.305
 "i33_stand":    ("inaug33", 25, 80, "Roosevelt takes the oath / inaugural stand, 4 March 1933"),
 "i33_speech":   ("inaug33", 186, 219.7, "Roosevelt delivering the 1933 inaugural address"),
 # inaug45 = gov.fdr.248
 "i45_portico":  ("inaug45", 1, 30, "fourth inauguration, White House South Portico, Jan 1945"),
 "i45_crowd":    ("inaug45", 37, 70, "crowd on the White House lawn, Jan 1945"),
 # morg_bonds = gov.fdr.268
 "mb_speak":     ("morg_bonds", 19, 60, "Henry Morgenthau Jr speaking to camera"),
 "mb_speak2":    ("morg_bonds", 72.4, 127.4, "Henry Morgenthau Jr speaking to camera (2)"),
 # sotu42 = gov.fdr.283 (FDR Library / NARS reconstruction, 1979)
 "so_capitol":   ("sotu42", 37, 48, "US Capitol exterior"),
 "so_house":     ("sotu42", 49, 66, "House wing of the Capitol"),
 "so_chamber":   ("sotu42", 85, 150, "Roosevelt addresses joint session, 6 Jan 1942 (wide)"),
 "so_fdr":       ("sotu42", 625, 700, "Roosevelt speaking, State of the Union 1942 (close)"),
 # funeral45 = gov.archives.arc.39058 (United News)
 "f_train":      ("funeral45", 85, 116, "crowds as the funeral train passes, April 1945"),
 "f_proc":       ("funeral45", 145, 162, "funeral procession, Washington"),
 "f_crowd":      ("funeral45", 169, 192, "mourners line the street"),
 "f_caisson":    ("funeral45", 199, 232, "caisson procession past the White House"),
 # worldwar2 = gov.fdr.42.2 (OWI 'The World at War')
 "ww_france":    ("worldwar2", 223, 254, "German advance through France, May-June 1940 (road signs, tanks)"),
 "ww_paris":     ("worldwar2", 270, 284, "Germans in Paris, June 1940"),
 "ww_compiegne": ("worldwar2", 319, 374, "French surrender at Compiegne, June 1940"),
 # worldwar1 = gov.fdr.42.1
 "ww_rally":     ("worldwar1", 649, 700, "Nazi party rally, 1930s"),
    "ch_speech": ("chautauqua36", 553.5, 670.5, "Roosevelt speaking at Chautauqua, NY, 14 Aug 1936 (FDR Library, from Universal footage)"),
    "ch_crowd": ("chautauqua36", 43, 90, "audience at Chautauqua amphitheater, 1936"),
    "hp_car": ("hydepark", 7.3, 72, "Roosevelt greets neighbours from his car, Hyde Park, Nov 1940 (colour)"),
}
