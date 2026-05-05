import requests
import csv
import os
import time
import urllib.parse
import sys

def fetch_pageviews(article, start_date, end_date):
    """
    Fetch daily pageviews for a given article from the Wikimedia REST API.
    Dates should be in YYYYMMDD format.
    """
    # URL encode the article title to handle special characters like ' and ( )
    encoded_article = urllib.parse.quote(article, safe='')
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/{encoded_article}/daily/{start_date}/{end_date}"
    
    headers = {
        'User-Agent': 'WikipediaAttentionSpanAnalysis/1.0 (contact: your-email@example.com)'
    }
    
    # print(f"Fetching data for {article}...") # Suppress verbosity for mass fetch
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()['items']
        else:
            print(f"  [FAILED] {article} (Status: {response.status_code})")
            return []
    except Exception as e:
        print(f"  [ERROR] {article} ({e})")
        return []

def save_to_csv(data, filename):
    if not data:
        return
    keys = data[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)

if __name__ == "__main__":
    topics = [
        # 1. Unexpected Death (Existing + New)
        ("Kobe_Bryant", "20200101", "20200701", "Unexpected Death"),
        ("Matthew_Perry", "20231001", "20240401", "Unexpected Death"),
        ("Chadwick_Boseman", "20200801", "20210201", "Unexpected Death"),
        ("Naya_Rivera", "20200701", "20210101", "Unexpected Death"),
        ("Prince_(musician)", "20160401", "20161001", "Unexpected Death"),
        ("David_Bowie", "20160101", "20160701", "Unexpected Death"),
        ("Stan_Lee", "20181101", "20190501", "Unexpected Death"),
        ("Stephen_Hawking", "20180301", "20180901", "Unexpected Death"),
        ("Avicii", "20180401", "20181001", "Unexpected Death"),
        ("XXXTentacion", "20180610", "20181210", "Unexpected Death"),

        # 2. Planned Transition (Existing + New)
        ("Elizabeth_II", "20220801", "20230301", "Planned Transition"),
        ("Coronation_of_Charles_III", "20230401", "20231001", "Planned Transition"),
        ("Wedding_of_Prince_Harry_and_Meghan_Markle", "20180401", "20181001", "Planned Transition"),
        ("United_States_presidential_election,_2020", "20201001", "20210401", "Planned Transition"),
        ("United_States_presidential_election,_2016", "20161001", "20170401", "Planned Transition"),
        ("Inauguration_of_Joe_Biden", "20210101", "20210701", "Planned Transition"),
        ("2018_FIFA_World_Cup", "20180601", "20181201", "Planned Transition"),
        ("2022_FIFA_World_Cup", "20221101", "20230501", "Planned Transition"),
        ("2016_Summer_Olympics", "20160701", "20170101", "Planned Transition"),
        ("Super_Bowl_LVIII", "20240101", "20240701", "Planned Transition"),

        # 3. Cultural Milestone (Existing + New)
        ("Barbie_(film)", "20230601", "20231201", "Cultural Milestone"),
        ("ChatGPT", "20221101", "20230501", "Cultural Milestone"),
        ("Oppenheimer_(film)", "20230601", "20231201", "Cultural Milestone"),
        ("Avengers:_Endgame", "20190401", "20191001", "Cultural Milestone"),
        ("Spider-Man:_No_Way_Home", "20211101", "20220501", "Cultural Milestone"),
        ("Pok%C3%A9mon_Go", "20160601", "20161201", "Cultural Milestone"),
        ("Squid_Game", "20210901", "20220301", "Cultural Milestone"),
        ("Elden_Ring", "20220101", "20220701", "Cultural Milestone"),
        ("Black_hole", "20190301", "20190901", "Cultural Milestone"),
        ("Game_of_Thrones_(season_8)", "20190401", "20191001", "Cultural Milestone"),

        # 4. Crisis & Disaster
        ("2023_Turkey%E2%80%93Syria_earthquakes", "20230201", "20230801", "Crisis & Disaster"),
        ("Notre-Dame_fire", "20190401", "20191001", "Crisis & Disaster"),
        ("2020_Beirut_explosion", "20200801", "20210201", "Crisis & Disaster"),
        ("Hurricane_Ian", "20220901", "20230301", "Crisis & Disaster"),
        ("2023_Al_Haouz_earthquake", "20230901", "20240301", "Crisis & Disaster"),
        ("2019%E2%80%9320_Australian_bushfire_season", "20191201", "20200601", "Crisis & Disaster"),
        ("Titan_submersible_implosion", "20230601", "20231201", "Crisis & Disaster"),
        ("2023_Hawaii_wildfires", "20230801", "20240201", "Crisis & Disaster"),
        ("November_2015_Paris_attacks", "20151101", "20160501", "Crisis & Disaster"),
        ("2023_Hamas-led_attack_on_Israel", "20231001", "20240401", "Crisis & Disaster"),

        # 5. Scientific/Space Breakthroughs
        ("James_Webb_Space_Telescope", "20211201", "20220801", "Scientific Breakthrough"),
        ("Large_Hadron_Collider", "20220401", "20221001", "Scientific Breakthrough"),
        ("Perseverance_(rover)", "20210201", "20210801", "Scientific Breakthrough"),
        ("Ingenuity_(helicopter)", "20210401", "20211001", "Scientific Breakthrough"),
        ("Artemis_1", "20221101", "20230501", "Scientific Breakthrough"),
        ("Double_Asteroid_Redirection_Test", "20220901", "20230301", "Scientific Breakthrough"),
        ("First_observation_of_gravitational_waves", "20160201", "20160801", "Scientific Breakthrough"),
        ("SpaceX_Starship", "20230401", "20231001", "Scientific Breakthrough"),
        ("New_Horizons", "20150701", "20160101", "Scientific Breakthrough"),
        ("Event_Horizon_Telescope", "20190401", "20191001", "Scientific Breakthrough"),

        # 6. Public Scandal
        ("Will_Smith%E2%80%93Chris_Rock_slapping_incident", "20220301", "20220901", "Public Scandal"),
        ("Depp_v._Heard", "20220401", "20221001", "Public Scandal"),
        ("Panama_Papers", "20160401", "20161001", "Public Scandal"),
        ("Cambridge_Analytica", "20180301", "20180901", "Public Scandal"),
        ("Partygate", "20211201", "20220601", "Public Scandal"),
        ("January_6_United_States_Capitol_attack", "20201201", "20210601", "Public Scandal"),
        ("Wagatha_Christie", "20220501", "20221101", "Public Scandal"),
        ("Trial_of_Kyle_Rittenhouse", "20211101", "20220501", "Public Scandal"),
        ("First_impeachment_of_Donald_Trump", "20191201", "20200601", "Public Scandal"),
        ("Acquisition_of_Twitter_by_Elon_Musk", "20220401", "20221001", "Public Scandal"),

        # 7. Ephemeral Fad
        ("Wordle", "20211201", "20220601", "Ephemeral Fad"),
        ("Fidget_spinner", "20170401", "20171001", "Ephemeral Fad"),
        ("Among_Us", "20200901", "20210301", "Ephemeral Fad"),
        ("Non-fungible_token", "20210301", "20210901", "Ephemeral Fad"),
        ("Fall_Guys", "20200801", "20210201", "Ephemeral Fad"),
        ("Threads_(social_network)", "20230701", "20240101", "Ephemeral Fad"),
        ("BeReal", "20220801", "20230201", "Ephemeral Fad"),
        ("Clubhouse_(app)", "20210201", "20210801", "Ephemeral Fad"),
        ("Pokemon_Go", "20160601", "20161201", "Ephemeral Fad"),
        ("Bottle_flip", "20160501", "20161101", "Ephemeral Fad"),

        # 8. Legal Rulings
        ("Obergefell_v._Hodges", "20150601", "20151201", "Legal Ruling"),
        ("Dobbs_v._Jackson_Women's_Health_Organization", "20220601", "20221201", "Legal Ruling"),
        ("Trump_v._United_States_(2024)", "20240401", "20241001", "Legal Ruling"),
        ("Bostock_v._Clayton_County", "20200501", "20201101", "Legal Ruling"),
        ("303_Creative_LLC_v._Elenis", "20230501", "20231101", "Legal Ruling"),
        ("New_York_State_Rifle_&_Pistol_Association,_Inc._v._Bruen", "20220501", "20221101", "Legal Ruling"),
        ("Whole_Woman's_Health_v._Hellerstedt", "20160501", "20161101", "Legal Ruling"),
        ("Students_for_Fair_Admissions_v._Harvard", "20230501", "20231101", "Legal Ruling"),
        ("West_Virginia_v._EPA", "20220501", "20221101", "Legal Ruling"),
        ("King_v._Burwell", "20150501", "20151101", "Legal Ruling")
    ]
    
    base_dir = os.path.dirname(__file__)
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    
    print(f"Starting mass fetch for {len(topics)} topics...")
    for article, start, end, category in topics:
        data = fetch_pageviews(article, start, end)
        if data:
            for item in data:
                item['category'] = category
            
            clean_name = article.replace('(', '').replace(')', '').replace(',', '').replace(':', '').replace('%27', '').replace('%C3%A9', 'e').replace('%E2%80%93', '-').replace('%2C', '').replace('%CA%BB', '').replace("'", "").replace(' ', '_')
            filename = os.path.join(data_dir, f"{clean_name}_views.csv")
            save_to_csv(data, filename)
            print(f"  [OK] {article}")
        else:
            print(f"  [FAILED] {article}")
        time.sleep(0.1) # Respect API limits
    print("Done!")
