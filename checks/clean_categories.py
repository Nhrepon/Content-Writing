#!/usr/bin/env python3
"""
Clean WP category descriptions: make them evergreen and SEO-friendly.
Remove "Category X:" prefixes, write descriptive blurbs.
Usage: python3 clean_categories.py [--dry-run]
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

# Evergreen SEO descriptions for each category
SEO_DESCRIPTIONS = {
    'fitness': 'Fitness gear, equipment, and accessories reviewed. Find the best tools to support your training, recovery, and active lifestyle.',
    'exercise': 'Exercise guides, equipment, and routines for every fitness level. Build strength, endurance, and healthy habits with the right plan.',
    'gadgets': 'Gadgets and tech essentials for modern life. Smart devices, accessories, and must-have tech, honestly reviewed.',
    'smart-home': 'Smart home devices, automation, and security gear reviewed. Build a connected, secure, and convenient living space.',
    'weight-loss': 'Weight loss strategies, supplements, and tools backed by science. Lose fat sustainably without fads or gimmicks.',
    'workout-guides': 'Workout plans, exercise guides, and training routines for all levels. Get fit with structured programs.',
    'electronics': 'Electronics reviews and buying guides. From headphones to smart displays, find the best tech for your needs.',
    'audio': 'Audio gear reviews: headphones, earbuds, speakers, and sound systems. Find the best sound for your lifestyle.',
    'laptops-computing': 'Laptop reviews, specs comparisons, and buying advice. Choose the right computer for work, gaming, or creativity.',
    'phones-tablets': 'Smartphone and tablet reviews, comparisons, and buying guides. Find the perfect mobile device.',
    'home-security': 'Home security cameras, smart locks, and alarm systems reviewed. Protect your home with the right technology.',
    'recovery-wellness': 'Recovery tools, wellness gadgets, and self-care essentials. Support your body\'s healing and relaxation.',
    'beauty-skincare': 'Skincare products, beauty gadgets, and routine guides. Achieve healthy, glowing skin with honest reviews.',
    'hair-care': 'Hair care tools, products, and techniques reviewed. Find the best solutions for your hair type and goals.',
    'eco-friendly': 'Eco-friendly products, sustainable gadgets, and green living tips. Make environmentally conscious choices.',
    'gift-guides': 'Gift ideas for every occasion and budget. Curated picks that people actually want.',
    'beauty-tech': 'Beauty tech devices, smart skincare tools, and at-home treatment gadgets. Elevate your beauty routine.',
    'health-sleep': 'Sleep improvement tools, wellness gadgets, and health tracking devices. Rest better and feel energized.',
    'home-kitchen': 'Kitchen gadgets, appliances, and cooking tools reviewed. Upgrade your culinary experience.',
    'fitness-tech': 'Fitness trackers, smart watches, and workout tech reviewed. Monitor your health and performance.',
    'ai-future-tech': 'AI gadgets, emerging tech, and future-forward devices. Stay ahead of the innovation curve.',
}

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

def fetch_all_categories():
    all_cats = []
    page = 1
    while True:
        d, code = api('GET', f'/categories?per_page=100&page={page}&_fields=id,name,slug,count,description,parent')
        if not d:
            break
        all_cats.extend(d)
        if len(d) < 100:
            break
        page += 1
    return all_cats

def get_seo_desc(name, slug):
    """Get or generate an SEO-friendly description."""
    # Check exact slug match first
    if slug in SEO_DESCRIPTIONS:
        return SEO_DESCRIPTIONS[slug]
    
    # Try name match (remove "Category X:" prefix if present)
    clean_name = re.sub(r'^Category\s*\d+\s*:\s*', '', name, flags=re.I).strip()
    for key, desc in SEO_DESCRIPTIONS.items():
        if key.lower().replace('-', '') in clean_name.lower().replace(' ', '').replace('&', ''):
            return desc
    
    # Generate generic description
    return f"Explore our guides and reviews on {clean_name.lower()}."

def update_category(cat_id, name, old_desc, new_desc):
    """Update category description."""
    updates = {'description': new_desc}
    if 'Category' in name:
        # Also clean up the name
        clean_name = re.sub(r'^Category\s*\d+\s*:\s*', '', name, flags=re.I).strip()
        updates['name'] = clean_name
        updates['slug'] = re.sub(r'[^\w\s-]', '', clean_name).strip().lower()
        updates['slug'] = re.sub(r'[-\s]+', '-', updates['slug'])
    
    _, code = api('POST', f'/categories/{cat_id}', updates)
    if code in [200, 201]:
        print(f'  Updated [{cat_id}] "{name}" -> "{updates.get("name", name)}"')
        return True
    print(f'    ERROR: Failed to update category {cat_id}: {code}')
    return False

def main():
    print('Fetching all categories...')
    all_cats = fetch_all_categories()
    print(f'Total categories: {len(all_cats)}')
    
    updates_needed = []
    for cat in all_cats:
        desc = cat.get('description', '')
        name = cat['name']
        
        # Check if description needs cleaning
        needs_update = False
        
        # Has "Category X:" prefix in name
        if re.match(r'^Category\s*\d+\s*:', name):
            needs_update = True
        
        # Description is generic placeholder
        if desc.startswith('Category ') and ':' in desc:
            needs_update = True
        
        if needs_update:
            new_desc = get_seo_desc(name, cat['slug'])
            updates_needed.append((cat, new_desc))
    
    print(f'\nCategories needing updates: {len(updates_needed)}')
    
    print('\nPreview changes:')
    for cat, new_desc in updates_needed[:10]:
        old_desc = cat.get('description', '')[:50]
        print(f'  [{cat["id"]}] "{cat["name"]}"')
        print(f'    OLD desc: "{old_desc}..."')
        print(f'    NEW desc: "{new_desc[:50]}..."')
        print()
    
    if not DRY:
        print('Starting updates...')
        updated_count = 0
        
        for cat, new_desc in updates_needed:
            cat_id = cat['id']
            if update_category(cat_id, cat['name'], cat.get('description', ''), new_desc):
                updated_count += 1
        
        print(f'\n=== SUMMARY ===')
        print(f'Categories updated: {updated_count}')
    else:
        print('\n[Dry run - no changes made]')

if __name__ == '__main__':
    main()
