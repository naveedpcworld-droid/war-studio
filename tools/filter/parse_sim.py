import json,sys
for p in sys.argv[2:]:
    d=json.load(open(p))
    for blk in d:
        t=blk.get('text','')
        if '"channels"' not in t: continue
        for c in json.loads(t)['channels']:
            a=c.get('about') or {}
            print(json.dumps({'src':sys.argv[1],'sim':c.get('similarityScore'),'id':a.get('channelId'),'name':a.get('channelName'),'subs':a.get('subscriberCount'),'views':a.get('viewCount'),'videos':a.get('videoCount'),'country':a.get('country'),'avglen':a.get('avgVideoLengthSeconds'),'joined':(a.get('joinedDate') or '')[:10],'last':a.get('lastVideoUploadDate'),'desc':(a.get('description') or '')[:200].replace('\n',' ')},ensure_ascii=False))
