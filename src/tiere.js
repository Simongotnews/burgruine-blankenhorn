// Was Schafe und Kühe zu sagen haben. Frei erfunden, wie alle Gespräche beim Herumlaufen.
export const TIER={
kuh:[
['Kuh',['Muh. Sagt mal, wo geht es hier am schnellsten zum Bahnhof, bitte?',[['Zu welchem Bahnhof?','Nach Güglingen. Der erste Zug kommt 1896. Ich bin gern etwas früher da.'],['Den gibt es noch nicht.','Muuuh. Dann warte ich hier. Gras ist ja da.']]]],
['Kuh',['Muh.',[['Nur muh?','Damit ist alles gesagt.'],['Muh!','Na also. Endlich einer mit Bildung.']]]],
['Kuh',['Ich kaue das von gestern noch mal durch. Andere nennen es Nachdenken.',[['Worüber denn?','Über Gras. Und abends über das große Ganze. Also über Gras.'],['Gefällt es Euch hier?','Vier Mägen, ein Berg. Ich kann nicht klagen.']]]],
['Kuh',['Muuuh. Verzeihung, steht Ihr auf meinem Mittagessen?',[['Oh, tut mir leid!','Macht nichts. Angewärmt schmeckt es besser.'],['Das ist eine ganze Wiese!','Ja. Und Ihr habt genau das gute Stück erwischt.']]]],
['Kuh',['Psst. Ist das Schaf mit den roten Streifen wieder da?',[['Das ist kein Schaf.','Dachte ich mir. Es blökt so schlecht.'],['Wo war es denn?','Bei den anderen Schafen. Es trägt eine Mütze. Sehr verdächtig.']]]],
['Kuh',['Fährt hier heute noch ein Karren, oder muss ich wieder laufen?',[['Wohin wollt Ihr?','Nach da drüben. Dort ist das Gras grüner.'],['Der Karren kommt gleich.','Das sagt das Pferd auch immer.']]]]],
schaf:[
['Schaf',['Möööh!',[['Wie bitte?','Möh.'],['Möööh!','Möööööh! Endlich spricht hier jemand ohne Akzent.']]]],
['Schaf',['Mäh. Ich zähle Hirten. Davon schläft man ein.',[['Und wie viele sind es?','Einer. Ich bin immer sofort fertig und hellwach.'],['Zählt doch Schafe.','Fünfzehn. Oder vierzehn. Mich vergesse ich gern.']]]],
['Schaf',['Bäääh. Ist der Berg schief, oder sind meine Beine verschieden lang?',[['Dreht Euch mal um.','Oh. Jetzt ist es andersherum schlimm.'],['Der Berg ist schief.','Dann ist ja gut. Ich hatte schon beim Schmied gefragt.']]]],
['Schaf',['Mö? Ist das Wolle, was Ihr da tragt? Kannte ich die?',[['Das ist Baumwolle.','Ein Baum mit Wolle! Und uns nennt man dumm.'],['Steht mir das?','Mir stand es besser.']]]],
['Schaf',['Määäh. Heute bin ich das schwarze Schaf. Wir wechseln uns ab.',[['Und morgen?','Morgen ist Gerlinde dran. Sie übt schon.'],['Ihr seid ein liebes Schaf.','Psst! Nicht so laut. Mein Ruf!']]]],
['Schaf',['Mööh-hö-hö! Kennst du den mit dem Wolf?',[['Nein, erzähl!','Ich auch nicht. Ich schlafe vorher immer ein.'],['Den kenne ich schon.','Schade. Dann lachen wir eben über den Hirten.']]]]],
lamm:[
['Lamm',['Mi! Ich bin schon groß. Fast ein ganzes Schaf.',[['Wie groß denn?','Sooo groß. Von unten gesehen.'],['Wo ist deine Mama?','Die Weiße da. Nein, die. Nein, warte.']]]],
['Lamm',['Möh! Nein, warte. Mäh! Nein … Ich übe noch.',[['Das klingt schon gut.','Möööhhh! Habt Ihr das gehört? Das war ich!'],['Versuch es mal mit Muh.','Muh? Damit darf ich nicht nach Hause kommen.']]]]]};
export const RUF={schaf:['Möööh!','Mäh.','Mö?','Möööööh …','Bäääh!','Mh.','MÖH!','Määäh-hä-hä','Mööh-hö-hö!'],lamm:['Mi!','Mäh?','Möhi!','Mi-hi-hi!'],kuh:['Muh.','Muuuh!','Muuuuuuh?','Mmmh.','Muh, bitte.']};
/* Jedes Tier bekommt eine eigene Rolle und eine eigene Stimme. Die Bahnhofskuh steht dem Tor am nächsten */
export function rollen(Z){const n={schaf:0,lamm:0,kuh:0};const K=Z.filter(z=>z.art=='kuh').sort((a,b)=>Math.hypot(a.x0+7,a.y0-20)-Math.hypot(b.x0+7,b.y0-20));const R=(a,b)=>a+Math.random()*(b-a);
for(const z of [...Z.filter(z=>z.art=='schaf'),...K]){const a=z.wer=z.art=='schaf'&&z.g.scale.x<1?'lamm':z.art;z.rolle=TIER[a][n[a]++%TIER[a].length];z.ho=a=='lamm'?R(1.28,1.5):a=='kuh'?R(.8,1.14):R(.74,1.2);z.bi=a=='kuh'?R(.86,1.06):R(.8,1.14)}
return Z.filter(z=>z.rolle)}
