import csv
rows = [
 ["Medium","https://medium.com","web2.0"],
 ["Dev.to","https://dev.to","web2.0"],
 ["Hashnode","https://hashnode.com","web2.0"],
 ["Blogger","https://www.blogger.com","web2.0"],
 ["Tumblr","https://www.tumblr.com","web2.0"],
 ["WordPress.com","https://wordpress.com","web2.0"],
 ["Substack","https://substack.com","web2.0"],
 ["Notion","https://notion.site","web2.0"],
 ["GitHub Pages","https://pages.github.com","hosting"],
 ["Netlify","https://www.netlify.com","hosting"],
 ["Vercel","https://vercel.com","hosting"],
 ["Google Business Profile","https://business.google.com","directory"],
 ["Bing Places","https://www.bingplaces.com","directory"],
 ["Yelp","https://biz.yelp.com","directory"],
 ["Foursquare","https://foursquare.com","directory"],
 ["Hotfrog","https://www.hotfrog.com","directory"],
 ["Manta","https://www.manta.com","directory"],
 ["LinkedIn","https://www.linkedin.com","social"],
 ["Facebook Page","https://www.facebook.com/pages/create","social"],
 ["Pinterest","https://www.pinterest.com","social"],
 ["Instagram","https://www.instagram.com","social"],
 ["Twitter/X","https://twitter.com","social"],
 ["YouTube","https://www.youtube.com","social"],
 ["SlideShare","https://www.slideshare.net","docs"],
 ["Scribd","https://www.scribd.com","docs"],
 ["Flickr","https://www.flickr.com","image"],
 ["Imgur","https://imgur.com","image"],
 ["Reddit","https://www.reddit.com","forum"],
 ["Quora","https://www.quora.com","forum"],
]
with open("easy_backlinks.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["name","url","type","status"]); 
    for r in rows: w.writerow(r+["todo"])
print("wrote", len(rows), "rows")
