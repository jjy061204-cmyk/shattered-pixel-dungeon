package com.shatteredpixel.shatteredpixeldungeon;

import com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob;
import com.badlogic.gdx.*;
import com.badlogic.gdx.backends.lwjgl3.*;
import com.badlogic.gdx.graphics.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.desktop.DesktopPlatformSupport;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.*;
import com.shatteredpixel.shatteredpixeldungeon.messages.Languages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.*;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.*;
import com.watabou.noosa.Game;
import com.watabou.utils.*;
import com.watabou.utils.Random;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.*;

public class AutoPlay extends ShatteredPixelDungeon {

	static class Sc { String name; int p; Routes.Caves c; boolean strong; String kind;
		Sc( String n, int p, Routes.Caves c, boolean s, String k ){ name=n; this.p=p; this.c=c; strong=s; kind=k; } }
	static ArrayList<Sc> list = new ArrayList<>();
	int idx = -1, turns, shots, stuck, noBoss, lastHP = -1, taken, maxHit, trapped, dodges, tenguSeen;
	boolean seenBoss, god, leaving, endShot; long lastReal = System.currentTimeMillis(), waitUntil, endAt; int endStage;
	HashMap<String, Integer> shotOf = new HashMap<>();
	HashMap<Object, String> giftState = new HashMap<>();
	TreeMap<String, Integer> events = new TreeMap<>();
	static final int GOD = 9000;

	static void log( String s ){ System.out.println( "AP " + s ); }

	public AutoPlay(){ super( new DesktopPlatformSupport() ); }

	public static void main( String[] a ){
		for (boolean s : new boolean[]{ false, true }){
			String t = s ? "S" : "";
			list.add( new Sc( "p06_dwarfking" + t, 6, null, s, "boss" ) );
			for (Routes.Caves c : Routes.Caves.values()) list.add( new Sc( "p11_" + c.name().toLowerCase() + t, 11, c, s, "boss" ) );
			list.add( new Sc( "p16_tengu" + t, 16, null, s, "boss" ) );
			list.add( new Sc( "p21_goo" + t, 21, null, s, "boss" ) );
		}
		for (int p : new int[]{ 1, 3, 5 }) list.add( new Sc( "p0" + p + "_halls", p, null, false, "look" ) );
		for (int p : new int[]{ 17, 20, 22, 25 }) list.add( new Sc( "p" + p + "_gifts", p, null, false, "gift" ) );
		int nb = 0; for (Class[] row : com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob.TIERS) for (Class c : row) nb++;
		for (int b = 0; b * 9 < nb; b++) list.add( new Sc( "p03_summon" + (b < 10 ? "0" : "") + b, 3, null, false, "summon" ) );
		list.add( new Sc( "p03_overlap", 3, null, false, "overlap" ) );
		list.add( new Sc( "p03_rose", 3, null, false, "rose" ) );
		list.add( new Sc( "p03_gear", 3, null, false, "rosegear" ) );
		list.add( new Sc( "p25_ending", 25, null, false, "end" ) );
		if (a.length > 0 && !a[0].isEmpty()) for (Iterator<Sc> it = list.iterator(); it.hasNext();) if (!it.next().name.matches( a[0] )) it.remove();
		Game.version = "4.0.2"; Game.versionCode = 922;
		new java.io.File( "ap" ).mkdirs();
		String base = new java.io.File( "ap/save" ).getAbsolutePath() + "/";
		Lwjgl3ApplicationConfiguration cfg = new Lwjgl3ApplicationConfiguration();
		cfg.setPreferencesConfig( base, Files.FileType.Absolute );
		SPDSettings.set( new Lwjgl3Preferences( new Lwjgl3FileHandle( base + SPDSettings.DEFAULT_PREFS_FILE, Files.FileType.Absolute ) ) );
		FileUtils.setDefaultFileProperties( Files.FileType.Absolute, base );
		SPDSettings.intro( false );
		SPDSettings.language( Languages.KOREAN );
		SPDSettings.challenges( Challenges.INVERTED_DUNGEON );
		cfg.setWindowedMode( 900, 720 );
		cfg.disableAudio( true );
		new Lwjgl3Application( new AutoPlay(), cfg );
	}

	@Override public void create(){
		super.create();
		Thread.setDefaultUncaughtExceptionHandler( new Thread.UncaughtExceptionHandler(){
			public void uncaughtException( Thread t, Throwable e ){ log( "CRASH in " + cur() ); e.printStackTrace( System.out ); System.out.flush(); Runtime.getRuntime().halt( 3 ); }
		} );
		GLog.update.add( new Signal.Listener<String>(){
			public boolean onSignal( String s ){ if (!s.trim().isEmpty()) System.out.println( "   log " + s.replace( '\n', ' ' ) ); return false; }
		} );
	}

	@Override protected void logException( Throwable tr ){ log( "EXCEPTION in " + cur() ); tr.printStackTrace( System.out ); }

	String cur(){ return idx >= 0 && idx < list.size() ? list.get( idx ).name : "-"; }

	void shot( String tag, int max ){
		String k = cur() + "_" + tag; int n = shotOf.containsKey( k ) ? shotOf.get( k ) : 0;
		if (n >= max) return;
		shotOf.put( k, n + 1 );
		Pixmap px = Pixmap.createFromFrameBuffer( 0, 0, Gdx.graphics.getBackBufferWidth(), Gdx.graphics.getBackBufferHeight() );
		PixmapIO.writePNG( Gdx.files.absolute( new java.io.File( "ap/" + k + "_" + n + ".png" ).getAbsolutePath() ), px, 6, true );
		px.dispose();
	}

	@Override public void render(){
		super.render();
		try { tick(); } catch (Exception e){ log( "TICKEX " + e ); e.printStackTrace( System.out ); stuck += 1000; if (stuck > 20000) next(); }
	}

	void tick() throws Exception {
		if (Game.scene() == null) return;
		if (idx == -1 && !leaving){
			if (!(Game.scene() instanceof WelcomeScene || Game.scene() instanceof TitleScene)) return;
			leaving = true;
			GamesInProgress.curSlot = 1; GamesInProgress.selectedClass = HeroClass.WARRIOR;
			if (!list.isEmpty() && list.get( 0 ).kind.equals( "overlap" )){ GamesInProgress.selectedClass = HeroClass.TAMER; AnotherMode.unlock( HeroClass.TAMER ); AnotherMode.selected = true; }
			Dungeon.hero = null; Dungeon.daily = false; Dungeon.initSeed();
			InterlevelScene.mode = InterlevelScene.Mode.DESCEND;
			Game.switchScene( InterlevelScene.class );
			return;
		}
		if (System.currentTimeMillis() - lastReal > 60000){
			lastReal = System.currentTimeMillis();
			log( "TIMEOUT 60s scene=" + Game.scene().getClass().getSimpleName() + " in " + cur() ); shot( "timeout", 1 );
			for (Map.Entry<Thread, StackTraceElement[]> e : Thread.getAllStackTraces().entrySet()) if (e.getKey().getName().contains( "Actor" ) || e.getKey().getName().contains( "Thread" )) log( e.getKey().getName() + " " + Arrays.toString( e.getValue() ) );
			if (Game.scene() instanceof GameScene) next(); else { finishAll(); }
			return;
		}
		if (endAt > 0){
			if (System.currentTimeMillis() < endAt) return;
			shot( "ending", 9 ); log( "ending stage " + endStage + " scene " + Game.scene().getClass().getSimpleName() );
			endAt = System.currentTimeMillis() + 2500; endStage++;
			if (endStage == 1){
				boolean keep = true; closeAll();
				for (Method m : InvertedDungeon.class.getDeclaredMethods()) if (m.getName().equals( "ending" )){ m.setAccessible( true ); m.invoke( null, true ); }
			} else if (endStage == 2){ closeAll(); endAt += 5000; }
			else finishAll();
			return;
		}
		if (Game.scene() instanceof InterlevelScene){
			Field f = InterlevelScene.class.getDeclaredField( "btnContinue" ); f.setAccessible( true );
			Object b = f.get( Game.scene() );
			if (b != null && ((com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton) b).active){
				Method m = null; Class c = b.getClass();
				while (m == null){ try { m = c.getDeclaredMethod( "onClick" ); } catch (NoSuchMethodException e){ c = c.getSuperclass(); } }
				m.setAccessible( true ); m.invoke( b );
			}
			return;
		}
		if (Game.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene && idx >= 0 && list.get( idx ).kind.equals( "rose" )){
			if (surfaceAt == 0) surfaceAt = System.currentTimeMillis() + 2500;
			if (System.currentTimeMillis() > surfaceAt){ shot( "surface", 1 ); finishAll(); }
			return;
		}
		if (!(Game.scene() instanceof GameScene)) return;
		if (live > 0){ Game.timeScale = 1f; if (System.currentTimeMillis() >= live){ live = System.currentTimeMillis() + 90; shot( liveTag, liveMax ); } }
		Hero h = Dungeon.hero;
		if (h == null || Dungeon.level == null) return;
		if (leaving){
			if (idx == -1 && h.ready){ leaving = false; next(); return; }
			if (idx >= 0 && Dungeon.depth == list.get( idx ).p && h.ready){ leaving = false; arrive(); }
			return;
		}
		Game.timeScale = holding || live > 0 ? 1f : 4f;
		if (holding) sample();
		if (System.currentTimeMillis() < waitUntil) return;
		if (h.sprite == null || Actor.processing() && !h.ready) return;
		if (!h.ready || h.curAction != null) return;
		step( h );
	}

	void finishAll(){ log( "DONE" ); System.out.flush(); Runtime.getRuntime().halt( 0 ); }

	void next(){
		if (idx >= 0){
			Sc s = list.get( idx );
			log( "END " + s.name + " turns=" + turns + " taken=" + taken + " maxHit=" + maxHit + " dodges=" + dodges + " trapped=" + trapped + " events=" + events );
		}
		idx++;
		if (idx >= list.size()){ finishAll(); return; }
		Sc s = list.get( idx );
		Hero h = Dungeon.hero;
		turns = shots = stuck = noBoss = taken = maxHit = trapped = dodges = tenguSeen = 0; lastHP = -1; seenBoss = false; endShot = false; giftState.clear(); events.clear(); marks.clear();
		Dungeon.challenges = Challenges.INVERTED_DUNGEON | (s.strong ? Challenges.STRONGER_BOSSES : 0);
		if (s.c != null) Routes.caves = s.c;
		Dungeon.level.locked = false;
		for (Buff b : h.buffs()) if (b instanceof LockedFloor || b.type == Buff.buffType.NEGATIVE) b.detach();
		Dungeon.generatedLevels.remove( (Integer) s.p );
		Level.beforeTransition();
		InterlevelScene.mode = InterlevelScene.Mode.RETURN;
		InterlevelScene.returnDepth = s.p; InterlevelScene.returnBranch = 0; InterlevelScene.returnPos = -1;
		leaving = true; lastReal = System.currentTimeMillis();
		Game.switchScene( InterlevelScene.class );
	}

	void arrive(){
		waitUntil = System.currentTimeMillis() + 2500;
		Sc s = list.get( idx ); Hero h = Dungeon.hero;
		while (h.lvl < s.p + 3) h.earnExp( h.maxExp(), AutoPlay.class );
		h.STR = 20;
		int up = s.p / 3;
		MeleeWeapon w = s.p <= 6 ? new Sword() : s.p <= 11 ? new Longsword() : new Greatsword();
		Armor ar = s.p <= 6 ? new MailArmor() : s.p <= 11 ? new ScaleArmor() : new PlateArmor();
		w.level( up ); ar.level( up ); w.identify(); ar.identify();
		h.belongings.weapon = w; h.belongings.armor = ar;
		h.updateHT( false ); log( "START " + s.name + " 화면층=" + InvertedDungeon.floor( s.p ) + " level=" + Dungeon.level.getClass().getSimpleName() + " feel=" + Dungeon.level.feeling + " view=" + Dungeon.level.viewDistance + "/" + h.viewDistance + " lvl=" + h.lvl + " HT=" + h.HT + " +" + up );
		h.HT = h.HP = GOD; lastHP = GOD;
		Arrays.fill( Dungeon.level.mapped, true );
		if (s.kind.equals( "gift" )){
			HashMap<Class, Boolean> have = new HashMap<>();
			PathFinder.buildDistanceMap( h.pos, Dungeon.level.passable, 9 );
			ArrayList<Integer> cells = new ArrayList<>();
			for (int i = 0; i < PathFinder.distance.length; i++) if (PathFinder.distance[i] < 9 && PathFinder.distance[i] > 2 && Actor.findChar( i ) == null) cells.add( i );
			Random.shuffle( cells );
			Class[] kinds = s.p <= 20 ? new Class[]{ Skeleton.class, Thief.class, DM100.class, Guard.class, Necromancer.class, Bat.class } : new Class[]{ Rat.class, Rat.class, Rat.class, Snake.class, Gnoll.class, Gnoll.class, Swarm.class, Crab.class, Slime.class };
			for (Class c : kinds){
				if (cells.isEmpty()) break;
				Mob m = (Mob) Reflection.newInstance( c ); m.pos = cells.remove( 0 ); m.state = m.HUNTING; GameScene.add( m );
				InvertedGift g = m.buff( InvertedGift.class );
				log( "  mob " + m.name() + " HT=" + m.HT + " gift=" + (g == null ? "없음" : g.kind + " " + g.name()) );
				if (g != null && !have.containsKey( c )){ have.put( c, true ); System.out.println( "   desc " + g.desc().replace( '\n', ' ' ) ); }
			}
		}
		if (s.kind.equals( "summon" )){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) m.destroy();
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m.sprite != null) m.sprite.killAndErase();
			ArrayList<Class> all = new ArrayList<>(); for (Class[] row : com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob.TIERS) all.addAll( Arrays.asList( row ) );
			int b = Integer.parseInt( s.name.substring( s.name.length() - 2 ) ); PathFinder.buildDistanceMap( h.pos, Dungeon.level.passable, 7 ); ArrayList<Integer> cells = new ArrayList<>();
			for (int d = 1; d <= 6; d++) for (int i = 0; i < PathFinder.distance.length; i++) if (PathFinder.distance[i] == d && Actor.findChar( i ) == null && Dungeon.level.heroFOV[i] && (i % 2 == 0 || d > 3)) cells.add( i );
			mine.clear(); bad.clear(); seen.clear(); samples = 0; holding = false;
			for (int i = b * 9; i < Math.min( all.size(), b * 9 + 9 ) && !cells.isEmpty(); i++){
				Mob m = TamerPartner.create( all.get( i ), 20, 1000 + i, null, false, null ); m.pos = cells.remove( 0 ); GameScene.add( m ); mine.add( m );
			}
		}
		if (s.kind.equals( "overlap" )) overlap( h );
		if (s.kind.equals( "rose" )) rose( h );
		if (s.kind.equals( "rosegear" )) gear( h );
		if (s.kind.equals( "end" )) for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m.alignment == Char.Alignment.ENEMY) m.destroy();
	}

	//메마른 장미: +9 유령을 부르고 꽃잎으로 +10 → 모험가의 영혼. 대기·공격·이동·보호막·설명 창·사라짐·저장
	long live = 0, surfaceAt = 0; String liveTag = ""; int liveMax = 0;
	com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose rose; com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero spirit; Mob dummy;
	void film( String tag, int max ){ liveTag = tag; liveMax = max; live = System.currentTimeMillis(); }
	void rose( Hero h ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		int w = Dungeon.level.width(), ht = Dungeon.level.height(); ox = Math.max( 7, Math.min( w - 8, h.pos % w ) ); oy = Math.max( 6, Math.min( ht - 7, h.pos / w ) );
		for (int x = -6; x <= 6; x++) for (int y = -5; y <= 5; y++) Level.set( at( x, y ), Math.abs( x ) == 6 || Math.abs( y ) == 5 ? Terrain.WALL : y < -1 && x < -2 ? Terrain.WATER : y < -1 && x > 0 ? Terrain.EMPTY_SP : Terrain.EMPTY );
		h.pos = at( 0, 0 ); h.sprite.place( h.pos ); Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); Dungeon.observe(); GameScene.updateFog();
		com.watabou.noosa.Camera.main.zoom( 7 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() );
		try { for (String n : new String[]{ "spawned", "given", "processed" }){ Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.class.getDeclaredField( n ); f.setAccessible( true ); f.setBoolean( null, true ); } 
			Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.class.getDeclaredField( "weapon" ); f.setAccessible( true ); f.set( null, null ); } catch (Exception e){ log( "QUEST " + e ); }
		rose = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose(); rose.level( 9 ); rose.identify(); rose.cursed = false; h.belongings.artifact = rose; rose.activate( h );
		log( "ROSE quest=" + com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.completed() + " actions=" + rose.actions( h ) );
		rose.execute( h, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.AC_SUMMON );
		for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero) spirit = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero) m;
	}
	String who(){ return spirit.sprite.getClass().getSimpleName() + " 이름=" + spirit.name() + " HP=" + spirit.HP + "/" + spirit.HT + " 장미=" + rose.level(); }
	void roseStep( Hero h ) throws Exception {
		if (turns == 1){ waitUntil = System.currentTimeMillis() + 900; return; }
		if (turns == 2){ log( "ROSE 전 " + who() ); shot( "ghost", 1 ); film( "change", 14 ); new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.Petal().doPickUp( h, h.pos ); log( "ROSE 뒤 " + who() ); waitUntil = System.currentTimeMillis() + 3500; return; }
		if (turns == 3){ film( "idle", 95 ); waitUntil = System.currentTimeMillis() + 10500; return; }
		if (turns == 4){ film( "move", 60 ); spirit.directTocell( at( -5, -3 ) ); h.rest( false ); h.next(); return; }
		if (turns <= 8){ h.rest( false ); h.next(); return; }
		if (turns == 9){ spirit.directTocell( at( 1, -3 ) ); h.rest( false ); h.next(); return; }
		if (turns <= 18){ h.rest( false ); h.next(); return; }
		if (turns == 19){ dummy = new Rat(); dummy.HT = dummy.HP = 4000; dummy.pos = at( -2, -2 ); GameScene.add( dummy ); spirit.directTocell( dummy.pos ); film( "hit", 45 ); h.rest( false ); h.next(); return; }
		if (turns <= 27){ h.rest( false ); h.next(); return; }
		if (turns == 28){ Buff.affect( spirit, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class ).setShield( 30 ); waitUntil = System.currentTimeMillis() + 700; film( "shield", 6 ); return; }
		if (turns == 29){ live = 0; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( spirit ) ); waitUntil = System.currentTimeMillis() + 500; return; }
		if (turns == 30){ Bundle b = new Bundle(); b.put( "g", spirit ); Mob g = (Mob) b.get( "g" ); Class now = g.sprite().getClass(); rose.level( 9 ); Class low = g.sprite().getClass(); rose.level( 10 );
			log( "ROSE 저장 뒤 +10=" + now.getSimpleName() + " +9=" + low.getSimpleName() + " 장미의 유령 그대로=" + (rose.status() != null) ); film( "die", 24 ); spirit.die( null ); waitUntil = System.currentTimeMillis() + 2200; return; }
		if (turns == 31){ live = 0; log( "ROSE 사라진 뒤 상태=" + rose.status() ); Game.switchScene( com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene.class ); waitUntil = System.currentTimeMillis() + 60000; return; }
	}

	//유령 전용 장비: 퀘스트 보상 받기(표시) → 장미의 유령에게 돌려주기(확인 창) → 모험의 기록·여정의 발걸음, 장미 강화에 따라 오르는지, 팔기·장착·변환 막힘, 저장
	com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon giftW; com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor giftA; Window gw;
	static final Class ROSE = com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.class;
	Object call( Object o, Class c, String m, Class[] t, Object... a ) throws Exception { Method x = c.getDeclaredMethod( m, t ); x.setAccessible( true ); return x.invoke( o, a ); }
	Window roseWindow() throws Exception { java.lang.reflect.Constructor k = Class.forName( ROSE.getName() + "$WndGhostHero" ).getDeclaredConstructor( ROSE ); k.setAccessible( true ); Window w = (Window) k.newInstance( rose ); GameScene.show( w ); return w; }
	Window top() throws Exception { Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true ); Window r = null; for (Object g : (ArrayList) f.get( Game.scene() )) if (g instanceof Window) r = (Window) g; return r; }
	void gear( Hero h ){
		rose( h ); rose.level( 2 );
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost g = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost(); g.pos = at( 0, -2 ); GameScene.add( g );
		giftW = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Spear(); giftW.level( 1 ); giftA = new MailArmor(); giftA.level( 3 );
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.weapon = giftW; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.armor = giftA;
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.enchant = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blazing(); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.glyph = new com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.Obfuscation();
		try {
			com.shatteredpixel.shatteredpixeldungeon.windows.WndSadGhost w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndSadGhost( g, 1 );
			call( w, w.getClass(), "selectReward", new Class[]{ com.shatteredpixel.shatteredpixeldungeon.items.Item.class }, giftW );
		} catch (Exception e){ log( "GEAR " + e ); e.printStackTrace( System.out ); }
		giftA.identify(); giftA.collect();
		log( "GEAR 받음 무기표시=" + giftW.ghostGift + " 갑옷표시=" + giftA.ghostGift + " 마법=" + giftW.enchantment + " 가방=" + h.belongings.contains( giftW ) + "/" + h.belongings.contains( giftA ) );
	}
	void gearStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 700; Class wc = Class.forName( ROSE.getName() + "$WndGhostHero" ), it = com.shatteredpixel.shatteredpixeldungeon.items.Item.class;
		if (turns == 1) return;
		if (turns == 2){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( giftW ) ); return; }
		if (turns == 3){ gw = roseWindow(); call( gw, wc, "confirmGift", new Class[]{ it }, giftW ); return; }
		if (turns == 4){ gw = roseWindow(); call( gw, wc, "confirmGift", new Class[]{ it }, giftW ); call( top(), top().getClass(), "onSelect", new Class[]{ int.class }, 0 ); top().hide();
			call( gw, wc, "confirmGift", new Class[]{ it }, giftA ); call( top(), top().getClass(), "onSelect", new Class[]{ int.class }, 0 ); top().hide();
			log( "GEAR 바뀜 " + rose.ghostWeapon().title() + " / " + rose.ghostArmor().title() + " 남은 원본=" + h.belongings.contains( giftW ) + "/" + h.belongings.contains( giftA ) + " 마법=" + rose.ghostWeapon().enchantment + "/" + rose.ghostArmor().glyph ); return; }
		if (turns == 5){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( rose.ghostWeapon() ) ); return; }
		if (turns == 6){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( rose.ghostArmor() ) ); return; }
		if (turns == 7){ com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon w = rose.ghostWeapon(); com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor a = rose.ghostArmor(); String s = "";
			while (rose.level() < 10){ rose.upgrade(); s += " 장미" + rose.level() + ":+" + w.level() + "/+" + a.level() + " " + w.min() + "~" + w.max() + " 막기" + a.DRMin() + "~" + a.DRMax(); }
			log( "GEAR 장미 따라 " + s ); log( "GEAR 유령 피해 " + spirit.damageRoll() + "," + spirit.damageRoll() + "," + spirit.damageRoll() + " 막기 " + spirit.drRoll() + " 힘=" + rose.ghostStrength() );
			for (com.shatteredpixel.shatteredpixeldungeon.items.EquipableItem e : new com.shatteredpixel.shatteredpixeldungeon.items.EquipableItem[]{ w, a }) log( "GEAR " + e.trueName() + " 팔기=" + com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper.canSell( e ) + " 값=" + e.value() + " 동작=" + e.actions( h ) + " 끼기=" + e.doEquip( h ) + " 강화가능=" + e.isUpgradable() + " 변환=" + call( new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTransmutation(), com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTransmutation.class, "usableOnItem", new Class[]{ it }, e ) );
			Bundle b = new Bundle(); b.put( "r", rose ); com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose r2 = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose) b.get( "r" ); log( "GEAR 저장 뒤 " + r2.ghostWeapon().title() + " / " + r2.ghostArmor().title() + " " + r2.ghostWeapon().getClass().getSimpleName() );
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AdventureRecord old = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AdventureRecord(); old.level( 10 ); b = new Bundle(); b.put( "o", old ); log( "GEAR 예전 +10 저장 → " + ((com.shatteredpixel.shatteredpixeldungeon.items.Item) b.get( "o" )).title() );
			old = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AdventureRecord(); old.setBase( 9 ); old.followRose( 2 ); b = new Bundle(); b.put( "o", old ); log( "GEAR 원래 +9였던 것 → " + ((com.shatteredpixel.shatteredpixeldungeon.items.Item) b.get( "o" )).title() );
			GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( w ) ); return; }
		if (turns == 8){ rose.ghostWeapon().collect(); rose.ghostArmor().collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (turns == 9){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, rose.ghostWeapon() ) ); return; }
		if (turns == 10){ Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AdventureRecord(), at( -1, 1 ) ); Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.armor.JourneySteps(), at( 1, -1 ) ); return; }
		if (turns == 11){ shot( "floor", 1 ); return; }
		next();
	}

	//큰 소환수 뒤의 묘비·풀·벽, 나란히 선 큰 소환수, 영웅 바로 앞을 막고 선 큰 소환수
	int ox, oy; Mob front;
	int at( int x, int y ){ return (oy + y) * Dungeon.level.width() + ox + x; }
	void overlap( Hero h ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		int w = Dungeon.level.width(), ht = Dungeon.level.height(); ox = Math.max( 9, Math.min( w - 10, h.pos % w ) ); oy = Math.max( 8, Math.min( ht - 9, h.pos / w ) );
		for (int x = -8; x <= 8; x++) for (int y = -7; y <= 7; y++) Level.set( at( x, y ), Math.abs( x ) == 8 || Math.abs( y ) == 7 ? Terrain.WALL : Terrain.EMPTY );
		int[][] st = { {-4,-3}, {-5,-2}, {-3,-3}, {3,-3}, {4,-3}, {5,-2}, {-4,2}, {-3,2}, {0,-4} };
		for (int[] q : st) Level.set( at( q[0], q[1] ), Terrain.STATUE );
		for (int[] q : new int[][]{ {2,1}, {3,1}, {4,1}, {5,2} }) Level.set( at( q[0], q[1] ), Terrain.HIGH_GRASS );
		h.pos = at( 0, 0 ); h.sprite.place( h.pos ); Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); Arrays.fill( Dungeon.level.mapped, true ); Dungeon.observe(); GameScene.updateFog();
		Object[][] ms = { { SummonMob.EarthLord.class, -4, -2 }, { SummonMob.ElderTreant.class, 4, -2 }, { SummonMob.Dullahan.class, 0, 1 }, { SummonMob.MountainTurtle.class, -4, 3 }, { SummonMob.FrogKing.class, 3, 2 },
				{ SummonMob.Goblin.class, -4, -4 }, { SummonMob.Griffin.class, 1, -6 }, { SummonMob.Unicorn.class, -1, -3 }, { SummonMob.Minotaur.class, -5, 3 }, { SummonMob.EarthLord.class, 7, 0 } };
		h.belongings.weapon = new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome();   //소환수 표시줄은 소환서가 있어야 나옴
		int i = 0;
		for (Object[] q : ms){ Mob m = TamerPartner.create( (Class) q[0], 20, 2000 + i, null, false, null ); m.pos = at( (Integer) q[1], (Integer) q[2] ); if (i != 2) m.state = m.PASSIVE; else front = m; m.HP = Math.max( 1, m.HT * (i + 1) / 10 ); i++; GameScene.add( m ); }
		com.watabou.noosa.Camera.main.zoom( 4 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() );
		ContractSeal a = h.belongings.artifact instanceof ContractSeal ? (ContractSeal) h.belongings.artifact : null;
		log( "SEAL equipped=" + (a != null) + " another=" + h.another + " cls=" + h.heroClass + " quick=" + (a == null ? -9 : Dungeon.quickslot.getSlot( a )) + (a == null ? "" : " actions=" + a.actions( h )) );
	}
	void overlapStep( Hero h, Sc s ) throws Exception {
		if (turns == 1){ waitUntil = System.currentTimeMillis() + 1200; return; }
		if (turns == 2){ shot( "a", 1 ); log( "FRONT 전 " + (front.pos - h.pos) ); h.rest( false ); h.next(); return; }
		if (turns <= 5){ h.rest( false ); h.next(); waitUntil = System.currentTimeMillis() + 500; return; }
		if (turns == 6){ log( "FRONT 뒤 " + (front.pos - h.pos) + " w=" + Dungeon.level.width() ); shot( "b", 1 ); waitUntil = System.currentTimeMillis() + 600; return; }
		if (turns == 7){
			ContractSeal a = (ContractSeal) h.belongings.artifact; Bundle b = new Bundle(); b.put( "x", a ); ContractSeal c = (ContractSeal) b.get( "x" );
			a.execute( h, ContractSeal.AC_DIRECT ); Field f = GameScene.class.getDeclaredField( "cellSelector" ); f.setAccessible( true ); com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector cs = (com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector) f.get( null ); cs.select( at( 3, 1 ), 0 );
			log( "SEAL 저장 " + c + " / 지시 뒤 front 목표" ); return; }
		if (turns <= 12){ h.rest( false ); h.next(); return; }
		if (turns == 13){ log( "FRONT 지시 뒤 " + (front.pos % Dungeon.level.width() - ox) + "," + (front.pos / Dungeon.level.width() - oy) );
			ContractSeal a = (ContractSeal) h.belongings.artifact; log( "벗기 " + a.doUnequip( h, true, true ) + " 칸=" + h.belongings.artifact + " 가방=" + h.belongings.backpack.contains( a ) + " 동작=" + a.actions( h ) + " 퀵=" + Dungeon.quickslot.getSlot( a ) ); return; }
		if (turns == 14){ ContractSeal a = h.belongings.getItem( ContractSeal.class ); a.execute( h, ContractSeal.AC_DIRECT ); ContractSeal.grant( h ); log( "벗은 뒤 grant: 칸=" + h.belongings.artifact ); a.doEquip( h ); log( "끼기 칸=" + h.belongings.artifact );
			//예전 저장: 가방에만 있던 인장 → 빈 유물 칸으로, 퀵슬롯은 그대로
			a.doUnequip( h, false, true ); Dungeon.quickslot.clearItem( a ); ContractSeal old = new ContractSeal(); old.collect( h.belongings.backpack ); Dungeon.quickslot.setSlot( 2, old );
			ContractSeal.grant( h ); int nn = 0; for (com.shatteredpixel.shatteredpixeldungeon.items.Item it : h.belongings) if (it instanceof ContractSeal) nn++;
			log( "옮기기 같은 것=" + (h.belongings.artifact == old) + " 모두=" + nn + " 퀵=" + Dungeon.quickslot.getSlot( old ) + " 효과 붙음=" + (h.buff( ContractSeal.Mark.class ) != null) ); return; }
		if (turns == 15){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); waitUntil = System.currentTimeMillis() + 600; bagShot = true; return; }
		next();
	}
	boolean bagShot;

	void closeAll() throws Exception {
		Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true );
		for (Object g : new ArrayList<Object>( (ArrayList) f.get( Game.scene() ) )) if (g instanceof Window) ((Window) g).hide();
	}

	void closeWindows() throws Exception {
		Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true );
		for (Object g : new ArrayList<Object>( (ArrayList) f.get( Game.scene() ) )) if (g instanceof Window){ shot( "window", list.get( idx ).kind.equals( "rosegear" ) ? 12 : 2 ); ((Window) g).hide(); }
	}

	HashSet<Integer> danger() throws Exception {
		HashSet<Integer> out = new HashSet<>();
		Field c = InvertedStrike.class.getDeclaredField( "cells" ), k = InvertedStrike.class.getDeclaredField( "kind" ); c.setAccessible( true ); k.setAccessible( true );
		for (Char ch : Actor.chars()) for (InvertedStrike s : ch.buffs( InvertedStrike.class )){
			String kind = k.get( s ).toString();
			String id = "strike_" + kind;
			if (!marks.contains( s )){ marks.add( s ); events.merge( id, 1, Integer::sum ); }
			shot( id, 2 );
			if (s.cooldown() <= 1.01f && !kind.equals( "SPAWN" )) for (int i : (int[]) c.get( s )) out.add( i );
		}
		return out;
	}
	ArrayList<Mob> mine = new ArrayList<>(); TreeMap<String, Integer> bad = new TreeMap<>(), seen = new TreeMap<>(); int samples; boolean holding, forced; long holdT;
	void sample(){
		try {
			Field f = com.watabou.noosa.MovieClip.class.getDeclaredField( "curAnim" ); f.setAccessible( true ); samples++; long dt = System.currentTimeMillis() - holdT;
			Field r = com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.class.getDeclaredField( "run" ), id = com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.class.getDeclaredField( "idle" ); r.setAccessible( true ); id.setAccessible( true );
			for (Mob m : mine) if (m.sprite != null && dt > 400){
				Object a = f.get( m.sprite ); String k = m.getClass().getSimpleName();
				if (a == r.get( m.sprite )) bad.merge( k, 1, Integer::sum );
				seen.merge( k + (a == id.get( m.sprite ) ? ".idle" : a == r.get( m.sprite ) ? ".RUN" : ".special"), 1, Integer::sum );
			}
			if (dt > 1200 && !forced){ forced = true; for (Mob m : mine) if (m.sprite instanceof com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite) ((com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite) m.sprite).playSpecial(); }
			if (dt > 600) shot( "a", 1 ); if (dt > 1700) shot( "b", 1 ); if (dt > 2100) shot( "c", 1 );
		} catch (Exception e){ log( "SAMPLE " + e ); }
	}
	HashSet<Object> marks = new HashSet<>();

	void step( Hero h ) throws Exception {
		Sc s = list.get( idx ); Level l = Dungeon.level;
		lastReal = System.currentTimeMillis(); turns++;
		if (h.HT != GOD){ h.HT = GOD; h.HP = Math.min( GOD, Math.max( h.HP, 1 ) ); if (lastHP < 0) lastHP = h.HP; }
		if (lastHP > 0 && h.HP < lastHP){ taken += lastHP - h.HP; maxHit = Math.max( maxHit, lastHP - h.HP ); }
		h.HP = GOD; lastHP = GOD;
		if (h.buff( Charm.class ) != null) h.buff( Charm.class ).detach();
		Buff hun = h.buff( Hunger.class ); if (hun != null) ((Hunger) hun).satisfy( 100 );
		closeWindows();
		Mob boss = null; StringBuilder st = new StringBuilder();
		for (Mob m : l.mobs){
			if (Char.hasProp( m, Char.Property.BOSS )){ boss = m; seenBoss = true; }
			for (InvertedGift g : m.buffs( InvertedGift.class )){
				String v = field( g, "cd" ) + "/" + field( g, "cry" ) + "/" + field( g, "used" );
				String old = giftState.put( g, v );
				if (old != null && (Integer.parseInt( v.split( "/" )[0] ) > Integer.parseInt( old.split( "/" )[0] ) || !v.endsWith( old.split( "/" )[2] ))){ events.merge( g.kind.name(), 1, Integer::sum ); shot( "gift_" + g.kind, 1 ); }
			}
		}
		if (turns % 20 == 1){
			int minions = 0; for (Mob m : l.mobs) if (m.alignment == Char.Alignment.ENEMY && m != boss) minions++;
			log( "  t" + turns + " boss=" + (boss == null ? "-" : boss.getClass().getSimpleName() + " " + boss.HP + "+" + boss.shielding() + "/" + boss.HT + (boss.isInvulnerable( Hero.class ) ? " 무적" : "")) + " enemies=" + minions + " taken=" + taken + " max=" + maxHit );
		}
		if (turns == 2 || turns == 40 || turns == 90 || turns == 150) shot( "t", 4 );

		if (s.kind.equals( "summon" )){
			if (holding){ holding = false; log( "SUMMON " + s.name + " n=" + mine.size() + " samples=" + samples + " runWhileStill=" + bad + " seen=" + seen ); next(); return; }
			if (turns <= 6){ int c = h.pos; for (int n : PathFinder.NEIGHBOURS8) if (l.passable[h.pos + n] && Actor.findChar( h.pos + n ) == null && turns % 2 == 0 && l.getTransition( h.pos + n ) == null){ c = h.pos + n; break; } go( h, c ); if (c == h.pos) h.next(); return; }
			holding = true; forced = false; holdT = System.currentTimeMillis(); waitUntil = holdT + 5000; Game.timeScale = 1f; return;
		}
		if (s.kind.equals( "overlap" )){ overlapStep( h, s ); return; }
		if (s.kind.equals( "rose" )){ roseStep( h ); return; }
		if (s.kind.equals( "rosegear" )){ gearStep( h ); return; }
		if (s.kind.equals( "look" )){ if (turns > 3) next(); else h.rest( false ); if (turns <= 3) h.next(); return; }
		if (s.kind.equals( "end" )){
			if (!l.adjacent( h.pos, l.exit() )){
				for (int n : PathFinder.NEIGHBOURS8) if (l.passable[l.exit() + n] && Actor.findChar( l.exit() + n ) == null){ h.pos = l.exit() + n; h.sprite.place( h.pos ); Dungeon.observe(); GameScene.updateFog(); break; }
				h.rest( false ); h.next(); return;
			}
			if (endStage == 0 && endAt == 0 && !endShot){ endShot = true; h.handle( l.exit() ); h.next(); endAt = System.currentTimeMillis() + 2500; }
			return;
		}
		if (boss instanceof Tengu && turns % 7 == 0) shot( "tengu", 5 );
		if (boss == null) noBoss++; else noBoss = 0;
		boolean tengu = l instanceof PrisonBossLevel;
		boolean won = tengu ? ((PrisonBossLevel) l).state() == PrisonBossLevel.State.WON : seenBoss && noBoss > 12;
		if (s.kind.equals( "boss" ) && won){ log( "WIN " + s.name ); shot( "win", 1 ); next(); return; }
		if (turns > (s.kind.equals( "gift" ) ? 160 : 600)){ log( s.kind.equals( "gift" ) ? "done" : "NOT FINISHED " + s.name ); shot( "end", 1 ); next(); return; }

		HashSet<Integer> bad = danger();
		if (bad.contains( h.pos ) && h.buff( Roots.class ) == null){
			int to = -1;
			for (int n : PathFinder.NEIGHBOURS8){ int c = h.pos + n; if (l.passable[c] && !l.avoid[c] && !bad.contains( c ) && Actor.findChar( c ) == null){ to = c; break; } }
			if (to == -1){ trapped++; log( "TRAPPED" ); } else { dodges++; go( h, to ); return; }
		}
		Mob best = null; int bd = 999;
		for (Mob m : l.mobs){
			if (m.alignment != Char.Alignment.ENEMY || !m.isAlive() || m.isInvulnerable( Hero.class ) || !l.heroFOV[m.pos] || m.invisible > 0) continue;
			int d = l.distance( h.pos, m.pos ); if (m == boss && d > 1) d += 2;
			if (d < bd){ bd = d; best = m; }
		}
		int goal;
		if (best != null) goal = best.pos;
		else if (tengu && ((PrisonBossLevel) l).state() == PrisonBossLevel.State.START){ warp( h, l, 10 + 25 * l.width() ); goal = h.pos; }
		else if (tengu && ((PrisonBossLevel) l).state() == PrisonBossLevel.State.FIGHT_PAUSE){
			Field f = PrisonBossLevel.class.getDeclaredField( "startHallway" ); f.setAccessible( true ); Rect r = (Rect) f.get( null );
			log( "PAUSE t" + turns ); shot( "pause", 1 ); warp( h, l, (r.left + r.width() / 2) + (r.top + 1) * l.width() ); goal = h.pos;
		}
		else if (boss instanceof VampireLord && boss.isInvulnerable( Hero.class ) && lamp( h, l ) != -1) goal = lamp( h, l );
		else if (boss != null && !boss.isInvulnerable( Hero.class )) goal = boss.pos;
		else if (l instanceof CityBossLevel && !seenBoss) goal = 7 + 33 * l.width();
		else if (l instanceof CavesBossLevel && !seenBoss) goal = nearPylon( h, l );
		else if (boss == null && !seenBoss && s.kind.equals( "boss" )) goal = l.width() / 2 + l.width() * (l.height() / 2);
		else { Mob any = null; for (Mob m : l.mobs) if (m.alignment == Char.Alignment.ENEMY && !m.isInvulnerable( Hero.class ) && (any == null || l.distance( h.pos, m.pos ) < l.distance( h.pos, any.pos ))) any = m; goal = any == null ? h.pos : any.pos; }
		go( h, goal );
	}

	void warp( Hero h, Level l, int cell ){
		h.pos = cell; h.sprite.place( cell ); Dungeon.observe(); GameScene.updateFog(); l.occupyCell( h );
	}
	int lamp( Hero h, Level l ){
		Mob b = null;
		for (Mob m : l.mobs) if (m instanceof CastleLight && !(m instanceof Chandelier) && !((CastleLight) m).lit && (b == null || l.distance( m.pos, h.pos ) < l.distance( b.pos, h.pos ))) b = m;
		return b == null ? -1 : b.pos;
	}
	int nearPylon( Hero h, Level l ) throws Exception {
		Field f = CavesBossLevel.class.getDeclaredField( "pylonPositions" ); f.setAccessible( true );
		int[] ps = (int[]) f.get( null ); int b = ps[0]; for (int c : ps) if (l.distance( c, h.pos ) < l.distance( b, h.pos )) b = c;
		PathFinder.buildDistanceMap( h.pos, l.passable ); int best = h.pos, bd = 999;
		for (int i = 0; i < l.length(); i++) if (PathFinder.distance[i] < Integer.MAX_VALUE && l.distance( i, b ) < bd){ bd = l.distance( i, b ); best = i; }
		return best;
	}

	int px = -1, same = 0;
	void go( Hero h, int cell ){
		if (h.pos == px) same++; else same = 0; px = h.pos;
		boolean ok = false;
		if (Dungeon.level.getTransition( cell ) != null) cell = h.pos;
		if (cell != h.pos){
			if (same > 6 && Actor.findChar( cell ) == null || same > 25){ int t = h.pos + PathFinder.NEIGHBOURS8[ Random.Int( 8 ) ]; if (Dungeon.level.passable[t]) cell = t; }
			if (Dungeon.level.getTransition( cell ) != null){ h.rest( false ); return; }
			ok = h.handle( cell );
			if (ok){ h.next(); return; }
		}
		h.rest( false );
	}
	static String field( Object o, String n ) throws Exception { Field f = o.getClass().getDeclaredField( n ); f.setAccessible( true ); return f.get( o ).toString(); }
}
