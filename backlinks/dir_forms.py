import csv
rows = [
 ["Google Business Profile","https://business.google.com/create"],
 ["Bing Places","https://www.bingplaces.com/"],
 ["Yelp","https://biz.yelp.com/signup"],
 ["Foursquare","https://foursquare.com/add-place"],
 ["Hotfrog","https://www.hotfrog.com/add-your-business"],
 ["Manta","https://www.manta.com/claim"],
 ["Brownbook","https://www.brownbook.net/add-business/"],
 ["Cylex","https://www.cylex.us/add-company.html"],
 ["Kompass","https://www.kompass.com/add-company/"],
 ["Yell","https://www.yell.com/add-business"],
 ["Scoot","https://www.scoot.co.uk/add-business"],
 ["Tupalo","https://www.tupalo.com/add"],
 ["Cybo","https://www.cybo.com/add"],
 ["Find-us-here","https://www.find-us-here.com/add-business"],
 ["LaCartes","https://www.lacartes.com/add"],
 ["Where2Go","https://www.where2go.com/add"],
]
with open("directory_submission_forms.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["name","submit_url","status"])
    for r in rows: w.writerow(r+["todo"])
print("wrote", len(rows))
