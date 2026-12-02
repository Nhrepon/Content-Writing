#!/usr/bin/env python3
"""
Clean WP tags: identify bad ones, update posts to remove them, delete the tags.
Usage: python3 clean_tags.py [--dry-run]
"""
import base64, json, re, sys, urllib.request, urllib.error
import os
sys.path.insert(0, os.path.dirname(__file__))

def load_config(path='wp_config.json'):
    with open(path) as f:
        return json.load(f)

cfg = load_config()
site = cfg['site_url'].rstrip('/')
creds = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
DRY = '--dry-run' in sys.argv

def api(method, path, body=None):
    url = site + '/wp-json/wp/v2' + path
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('Authorization', 'Basic ' + creds)
    req.add_header('User-Agent', 'curl/8.9.1')
    req.add_header('Content-Type', 'application/json')
    try:
        resp = urllib.request.urlopen(req)
        return json.loads(resp.read().decode()), resp.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode()), e.code

def fetch_all_tags():
    """Fetch all tags across all pages."""
    all_tags = []
    page = 1
    while True:
        d, code = api('GET', f'/tags?per_page=100&page={page}')
        if not d:
            break
        all_tags.extend(d)
        # Check headers for total pages
        print(f'  fetched page {page}, got {len(d)} tags (total so far: {len(all_tags)})')
        if len(d) < 100:
            break
        page += 1
    return all_tags

def classify_tag(tag):
    """Return 'keep' or 'remove' based on heuristics."""
    name = tag['name']
    slug = tag['slug']
    count = tag['count']
    
    # REMOVE: pure numbers or number-only slugs
    if re.match(r'^\d+$', slug):
        return 'remove'
    if re.match(r'^\d+[-/]\d+$', slug):
        return 'remove'
    
    # REMOVE: single short words that are prepositions/articles
    single_words = {'a', 'an', 'the', 'of', 'in', 'for', 'on', 'at', 'to', 'by', 
                    'with', 'from', 'up', 'out', 'about', 'into', 'over', 'under',
                    'vs', 'and', 'or', 'but', 'not', 'no', 'yes', 'it', 'is', 'are',
                    'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do',
                    'does', 'did', 'will', 'would', 'shall', 'should', 'can', 'could',
                    'may', 'might', 'must', 'am', 'i', 'me', 'my', 'we', 'our', 'you',
                    'your', 'he', 'him', 'his', 'she', 'her', 'they', 'them', 'their',
                    'its', 'this', 'that', 'these', 'those', 'what', 'which', 'who',
                    'whom', 'when', 'where', 'why', 'how', 'all', 'each', 'every',
                    'both', 'few', 'more', 'most', 'other', 'some', 'such', 'than',
                    'too', 'very', 'just', 'also', 'as', 'if', 'so', 'or', 'at'}
    if slug.split('-')[0] in single_words:
        return 'remove'
    
    # REMOVE: year-stamped tags ("of 2026", "2026", etc.)
    if re.search(r'\b202[0-9]\b', name) or re.search(r'\bof\s*202\d?\b', name, re.I):
        return 'remove'
    if re.match(r'^202\d$', slug):
        return 'remove'
    
    # REMOVE: extremely long slugs (>80 chars) that look auto-generated
    if len(slug) > 80:
        return 'remove'
    
    # REMOVE: comparison-only tags with vs/but
    if 'vs' in slug and slug.count('vs') >= 1:
        # But keep reasonable comparison tags like "apple-watch-vs-garmin"
        parts = slug.split('-vs-')
        if len(parts) == 2 and len(parts[0]) < 30 and len(parts[1]) < 30:
            pass  # might keep
        else:
            return 'remove'
    
    # REMOVE: if count is 0 AND slug looks auto-generated/comparison-y
    if count == 0:
        # Check for patterns typical of auto-generated comparison tags
        if 'vs' in slug and ('or' in slug or 'and' in slug):
            return 'remove'
        if len(slug) > 50:
            return 'remove'
    
    # KEEP: reasonable length, not purely numeric, no year stamp
    return 'keep'

def get_posts_using_tag(tag_id):
    """Get posts that use a specific tag."""
    posts = []
    page = 1
    while True:
        d, code = api('GET', f'/posts?per_page=50&tags={tag_id}&context=edit&_fields=id,tags')
        if not d:
            break
        posts.extend(d)
        if len(d) < 50:
            break
        page += 1
    return posts

def remove_tag_from_post(post_id, tag_id_to_remove):
    """Remove a tag from a post."""
    # Get current post
    d, code = api('GET', f'/posts/{post_id}?_fields=tags')
    if code != 200:
        print(f'    WARNING: Could not fetch post {post_id}')
        return False
    current_tags = d.get('tags', [])
    if tag_id_to_remove not in current_tags:
        return True  # Already removed
    
    new_tags = [t for t in current_tags if t != tag_id_to_remove]
    _, code = api('POST', f'/posts/{post_id}', {'tags': new_tags})
    if code in [200, 201]:
        return True
    print(f'    ERROR: Failed to update post {post_id}: {code}')
    return False

def delete_tag(tag_id, tag_name):
    """Delete a tag."""
    _, code = api('DELETE', f'/tags/{tag_id}?force=true')
    if code in [200, 201]:
        return True
    print(f'    ERROR: Failed to delete tag {tag_id} ({tag_name}): {code}')
    return False

def main():
    print('Fetching all tags...')
    all_tags = fetch_all_tags()
    print(f'Total tags fetched: {len(all_tags)}')
    
    # Classify
    keep = []
    remove = []
    for tag in all_tags:
        classification = classify_tag(tag)
        if classification == 'keep':
            keep.append(tag)
        else:
            remove.append(tag)
    
    print(f'\nClassification:')
    print(f'  Tags to KEEP:   {len(keep)}')
    print(f'  Tags to REMOVE: {len(remove)}')
    
    # Show some examples
    print('\nSample REMOVED tags:')
    for t in remove[:20]:
        print(f'  [{t["id"]}] {t["name"]} (count={t["count"]}, slug={t["slug"]})')
    
    print('\nSample KEPT tags:')
    for t in keep[:20]:
        print(f'  [{t["id"]}] {t["name"]} (count={t["count"]})')
    
    if not DRY:
        print('\nStarting cleanup...')
        removed_count = 0
        deleted_count = 0
        
        for tag in remove:
            tag_id = tag['id']
            tag_name = tag['name']
            print(f'\nProcessing tag [{tag_id}] "{tag_name}" (count={tag["count"]})...')
            
            # Get posts using this tag
            if tag['count'] > 0:
                posts = get_posts_using_tag(tag_id)
                print(f'  Found {len(posts)} posts using this tag')
                
                for post in posts:
                    if remove_tag_from_post(post['id'], tag_id):
                        removed_count += 1
                        print(f'    Removed from post {post["id"]}')
            
            # Delete the tag
            if delete_tag(tag_id, tag_name):
                deleted_count += 1
                print(f'  Tag deleted')
            else:
                print(f'  Tag deletion failed')
        
        print(f'\n=== SUMMARY ===')
        print(f'Posts updated: {removed_count}')
        print(f'Tags deleted: {deleted_count}')
        print(f'Remaining tags: {len(keep)}')
    else:
        print('\n[Dry run - no changes made]')

if __name__ == '__main__':
    main()
