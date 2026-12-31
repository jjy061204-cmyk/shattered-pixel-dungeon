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
import com.shatteredpixel.shatteredpixeldungeon.items.BladeOil;
import com.shatteredpixel.shatteredpixeldungeon.items.DevRemote;
import com.shatteredpixel.shatteredpixeldungeon.items.DevSummoner;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.OilFlask;
import com.shatteredpixel.shatteredpixeldungeon.items.OilKit;
import com.shatteredpixel.shatteredpixeldungeon.items.TengusMask;
import com.shatteredpixel.shatteredpixeldungeon.items.Synthesis;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.*;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.*;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.*;
import com.shatteredpixel.shatteredpixeldungeon.messages.Languages;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.*;
import com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton;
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
		list.add( new Sc( "p03_book", 3, null, false, "book" ) );
		list.add( new Sc( "p01_start", 1, null, false, "start" ) ); More.list( list );
		list.add( new Sc( "p06_shop", 6, null, false, "shop" ) );
		list.add( new Sc( "p03_fairy", 3, null, false, "fairy" ) );
		list.add( new Sc( "p03_coin", 3, null, false, "coin" ) );
		list.add( new Sc( "p03_msub", 3, null, false, "msub" ) );
		list.add( new Sc( "p03_thrower", 3, null, false, "thrower" ) );
		list.add( new Sc( "p03_bows", 3, null, false, "bows" ) );
		list.add( new Sc( "p03_bowfx", 3, null, false, "bowfx" ) );
		list.add( new Sc( "p03_devbow", 3, null, false, "devbow" ) );
		list.add( new Sc( "p03_bow3", 3, null, false, "bow3" ) );
		list.add( new Sc( "p03_glad", 3, null, false, "glad" ) );
		list.add( new Sc( "p03_craft", 3, null, false, "craft" ) );
		list.add( new Sc( "n03_foods", 3, null, false, "foods" ) );
		list.add( new Sc( "n03_frag0", 3, null, false, "frag" ) );
		list.add( new Sc( "n03_frag1", 3, null, false, "frag" ) );
		list.add( new Sc( "n03_fragS1", 3, null, false, "frag" ) );
		list.add( new Sc( "p03_arms", 3, null, false, "arms" ) );
		list.add( new Sc( "p03_synth", 3, null, false, "synth" ) );
		list.add( new Sc( "p03_relic", 3, null, false, "relic" ) );
		list.add( new Sc( "p03_wands", 3, null, false, "wands" ) );
		list.add( new Sc( "p03_oil", 3, null, false, "oil" ) );
		list.add( new Sc( "p06_oilshop", 6, null, false, "oilshop" ) );
		for (int i = 0; i < 4; i++) list.add( new Sc( "p11_vmonkey" + i, 11, Routes.Caves.GNOLL_EMPIRE, i % 2 == 1, "vmonkey" ) );
		list.add( new Sc( "p11_vedge", 11, Routes.Caves.GNOLL_EMPIRE, false, "vedge" ) );
		for (int p : new int[]{ 8, 12, 17, 22, 3 }) list.add( new Sc( "p" + (p < 10 ? "0" : "") + p + "_robe", p, null, false, "robe" ) );
		for (int p : new int[]{ 8, 18, 22, 3 }) list.add( new Sc( "n" + (p < 10 ? "0" : "") + p + "_knightpx", p, null, false, "knightpx" ) );
		for (int p : new int[]{ 8, 18, 22, 3 }) list.add( new Sc( "n" + (p < 10 ? "0" : "") + p + "_maguspx", p, null, false, "knightpx" ) );
		for (String k : new String[]{ "tamerpx", "summonpx" }) for (int p : new int[]{ 8, 3 }) list.add( new Sc( "n0" + p + "_" + k, p, null, false, "knightpx" ) );
		list.add( new Sc( "p03_joseon", 3, null, false, "joseon" ) );
		list.add( new Sc( "p25_city", 25, null, false, "city" ) );
		for (int i = 0; i < 8; i++){ list.add( new Sc( "p25_champ" + i, 25, null, false, "champ" ) ); list.add( new Sc( "p25_champ" + i + "S", 25, null, true, "champ" ) ); }
		for (int i = 0; i < 2; i++){ list.add( new Sc( "p25_volt" + i, 25, null, false, "volt" ) ); list.add( new Sc( "p25_volt" + i + "S", 25, null, true, "volt" ) ); }
		for (int i = 0; i < 16; i++) for (String k : new String[]{ "A", "B", "AS", "BS" }) list.add( new Sc( "p25_aims" + (i < 10 ? "0" : "") + i + k, 25, null, k.endsWith( "S" ), "aims" ) );
		for (int i = 0; i < 16; i++){ list.add( new Sc( "p25_dark" + (i < 10 ? "0" : "") + i, 25, null, false, "dark" ) ); list.add( new Sc( "p25_dark" + (i < 10 ? "0" : "") + i + "S", 25, null, true, "dark" ) ); }
		for (int i = 0; i < 4; i++) list.add( new Sc( "p25_trick" + i, 25, null, false, "trick" ) );
		for (int i = 0; i < 8; i++){ list.add( new Sc( "p25_friend" + i, 25, null, false, "friend" ) ); list.add( new Sc( "p25_friend" + i + "S", 25, null, true, "friend" ) ); }
		list.add( new Sc( "p25_surf", 25, null, false, "surf" ) );
		list.add( new Sc( "n03_maguslag", 3, null, false, "lag" ) ); list.add( new Sc( "n25_maguslag", 25, null, false, "lag" ) );
		list.add( new Sc( "p16_key", 16, null, false, "key" ) ); list.add( new Sc( "n10_key", 10, null, false, "key" ) );
		list.add( new Sc( "p08_dev", 8, null, false, "dev" ) ); list.add( new Sc( "n08_dev", 8, null, false, "dev" ) );
		list.add( new Sc( "n03_powers", 3, null, false, "powers" ) ); list.add( new Sc( "n03_omens", 3, null, false, "omens" ) ); list.add( new Sc( "n03_lantern", 3, null, false, "lantern" ) ); list.add( new Sc( "n03_tamerarts", 3, null, false, "arts4" ) ); list.add( new Sc( "n03_tamerevo", 3, null, false, "evo" ) ); list.add( new Sc( "n03_market", 3, null, false, "market" ) ); list.add( new Sc( "n03_rift", 3, null, false, "rift" ) ); list.add( new Sc( "n03_summonarts", 3, null, false, "arts4" ) );
		list.add( new Sc( "n03_splash", 3, null, false, "splash" ) ); list.add( new Sc( "n03_anotherui", 3, null, false, "anotherui" ) );
		list.add( new Sc( "p03_text", 3, null, false, "text" ) );
		list.add( new Sc( "n03_magus", 3, null, false, "magus" ) ); list.add( new Sc( "n03_maguswater", 3, null, false, "water" ) ); list.add( new Sc( "n03_magusstars", 3, null, false, "stars" ) ); list.add( new Sc( "n03_magusmana", 3, null, false, "manapot" ) ); list.add( new Sc( "n03_maguselem", 3, null, false, "mageelem" ) ); list.add( new Sc( "n03_knight", 3, null, false, "knight" ) ); list.add( new Sc( "n03_knighttwin", 3, null, false, "twin" ) );
		list.add( new Sc( "n10_archmage", 10, null, false, "boss" ) ); list.add( new Sc( "n10_archmageS", 10, null, true, "boss" ) ); list.add( new Sc( "p16_archmage", 16, null, false, "boss" ) ); list.add( new Sc( "n10_knight", 10, null, false, "boss" ) );
		for (int i = 0; i < 4; i++) list.add( new Sc( "p11_vlance" + i, 11, Routes.Caves.GNOLL_EMPIRE, i % 2 == 1, "vlance" ) );
		for (int p : new int[]{ 2, 3, 4, 5, 7, 8, 9, 10 }) list.add( new Sc( "p" + (p < 10 ? "0" : "") + p + "_early", p, null, false, "early" ) );
		list.add( new Sc( "p25_ending", 25, null, false, "end" ) );
		if (a.length > 0 && !a[0].isEmpty()) for (Iterator<Sc> it = list.iterator(); it.hasNext();) if (!it.next().name.matches( a[0] )) it.remove();
		Game.version = "0.1.2-INDEV"; Game.versionCode = 937;
		new java.io.File( "ap" ).mkdirs();
		String base = new java.io.File( "ap/save" ).getAbsolutePath() + "/";
		Lwjgl3ApplicationConfiguration cfg = new Lwjgl3ApplicationConfiguration();
		cfg.setPreferencesConfig( base, Files.FileType.Absolute );
		SPDSettings.set( new Lwjgl3Preferences( new Lwjgl3FileHandle( base + SPDSettings.DEFAULT_PREFS_FILE, Files.FileType.Absolute ) ) );
		FileUtils.setDefaultFileProperties( Files.FileType.Absolute, base );
		SPDSettings.intro( false );
		SPDSettings.language( Languages.KOREAN );
		SPDSettings.challenges( Challenges.INVERTED_DUNGEON );
		if (!list.isEmpty() && list.get( 0 ).kind.matches( "city|champ|dark|trick|book|start|shop|coin|msub|thrower|bows|bowfx|bow3|glad|craft|foods|frag|devbow|arms|synth|relic|wands|oil|oilshop|joseon|vmonkey|robe|text|magus|water|manapot|mageelem|knight|twin|knightpx|dev|lag|splash|anotherui|powers|omens|arts4|evo|market|rift" )){ cfg.setWindowedMode( 675, 1500 ); SPDSettings.put( SPDSettings.KEY_FULLSCREEN, false ); SPDSettings.scale( 5 ); SPDSettings.interfaceSize( 0 ); }   //세로 휴대폰 화면 (135x300칸)
		else cfg.setWindowedMode( 900, 720 );
		cfg.disableAudio( true );
		new Lwjgl3Application( new AutoPlay(), cfg );
	}

	@Override public void create(){
		super.create(); probe();
		Thread.setDefaultUncaughtExceptionHandler( new Thread.UncaughtExceptionHandler(){
			public void uncaughtException( Thread t, Throwable e ){ log( "CRASH in " + cur() + " 마지막 창 " + vHow ); e.printStackTrace( System.out ); System.out.flush(); AutoPlay.stop( 3 ); }
		} );
		GLog.update.add( new Signal.Listener<String>(){
			public boolean onSignal( String s ){ if (!s.trim().isEmpty()) System.out.println( "   log " + s.replace( '\n', ' ' ) ); return false; }
		} );
	}

	@Override protected void logException( Throwable tr ){ log( "EXCEPTION in " + cur() + " 마지막 창 " + vHow ); tr.printStackTrace( System.out ); }

	String cur(){ return idx >= 0 && idx < list.size() ? list.get( idx ).name : "-"; }

	void shot( String tag, int max ){
		String k = cur() + "_" + tag; int n = shotOf.containsKey( k ) ? shotOf.get( k ) : 0;
		if (n >= max) return;
		shotOf.put( k, n + 1 );
		Pixmap px = Pixmap.createFromFrameBuffer( 0, 0, Gdx.graphics.getBackBufferWidth(), Gdx.graphics.getBackBufferHeight() );
		PixmapIO.writePNG( Gdx.files.absolute( new java.io.File( "ap/" + k + "_" + n + ".png" ).getAbsolutePath() ), px, 6, true );
		px.dispose();
	}

	//화면이 25초 넘게 멈추면 모든 스레드가 무엇을 하고 있었는지 적고 끝냄
	volatile long beatAt = 0;
	void guard(){ final Thread main = Thread.currentThread(); Thread w = new Thread( "지킴이" ){ @Override public void run(){ while (true){ try { Thread.sleep( 2000 ); } catch (InterruptedException e){ return; } if (System.currentTimeMillis() - beatAt < 25000) continue;
		for (int i = 0; i < 2; i++){ for (Map.Entry<Thread, StackTraceElement[]> e : Thread.getAllStackTraces().entrySet()) if (e.getKey() == main || e.getKey().getName().contains( "Actor" )){ StringBuilder b = new StringBuilder( "FROZEN " + e.getKey().getName() + " " + e.getKey().getState() ); int n = 0; for (StackTraceElement q : e.getValue()) if (n++ < 22) b.append( "\n   " ).append( q ); log( b.toString() ); } try { Thread.sleep( 700 ); } catch (InterruptedException e){ return; } }
		System.out.flush(); AutoPlay.stop( 0 ); } } }; w.setDaemon( true ); w.start(); }
	@Override public void render(){
		if (beatAt == 0){ beatAt = System.currentTimeMillis(); guard(); } beatAt = System.currentTimeMillis();
		long t0 = System.nanoTime(); lagFrom = t0; if (lagOn && lagPrev > 0){ lagWhole.add( (t0 - lagPrev) / 1e6f ); } if (lagGl != null) lagGl.reset(); lagPrev = lagOn ? t0 : 0;
		super.render();
		lagFrom = 0; if (lagOn){ lagCpu.add( (System.nanoTime() - t0) / 1e6f ); lagDraw.add( (float) lagGl.getDrawCalls() ); lagCall.add( (float) lagGl.getCalls() ); }
		try { monkey(); } catch (Exception e){ log( "TICKEX monkey " + e + " 마지막 " + vHow ); e.printStackTrace( System.out ); }
		try { tick(); } catch (Exception e){ log( "TICKEX " + e + " 마지막 창 " + vHow ); e.printStackTrace( System.out ); stuck += 1000; if (stuck > 20000) next(); }
	}

	void tick() throws Exception {
		if (Game.scene() == null) return;
		if (idx == -1 && !leaving){
			if (!(Game.scene() instanceof WelcomeScene || Game.scene() instanceof TitleScene)) return;
			leaving = true;
			GamesInProgress.curSlot = 1; GamesInProgress.selectedClass = HeroClass.WARRIOR;
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "overlap|book|fairy|robe" )){ GamesInProgress.selectedClass = HeroClass.TAMER; openHero( HeroClass.TAMER ); AnotherMode.selected = true; }
			if (!list.isEmpty() && list.get( 0 ).name.matches( ".*(archmage|magus).*" )){ GamesInProgress.selectedClass = HeroClass.MAGE; openHero( HeroClass.MAGE ); AnotherMode.selected = true; }
			if (!list.isEmpty() && list.get( 0 ).name.matches( ".*knight.*" )){ GamesInProgress.selectedClass = HeroClass.WARRIOR; openHero( HeroClass.WARRIOR ); AnotherMode.selected = true; }
			if (!list.isEmpty() && list.get( 0 ).name.matches( ".*(tamer|summon)px" )){ GamesInProgress.selectedClass = HeroClass.TAMER; openHero( HeroClass.TAMER ); AnotherMode.selected = list.get( 0 ).name.contains( "summon" ); }
			if (!list.isEmpty() && list.get( 0 ).name.startsWith( "n" )) SPDSettings.challenges( 0 );
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "powers|omens|lantern|gold.?" )){ GamesInProgress.selectedClass = HeroClass.COLLECTOR; openHero( HeroClass.COLLECTOR ); AnotherMode.selected = true; }
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "arts4|evo" )){ GamesInProgress.selectedClass = HeroClass.TAMER; openHero( HeroClass.TAMER ); AnotherMode.selected = list.get( 0 ).name.contains( "summon" ); }
			SPDSettings.devTools( true ); SPDSettings.experiment( !list.isEmpty() && list.get( 0 ).kind.equals( "dev" ) );
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "coin|poker" )) GamesInProgress.selectedClass = HeroClass.GAMBLER;
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "thrower|bows|bowfx|bow3" )) GamesInProgress.selectedClass = HeroClass.HUNTRESS;
			if (!list.isEmpty() && list.get( 0 ).kind.equals( "craft" )) GamesInProgress.selectedClass = HeroClass.MAGE;
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "vlance|vmonkey|vedge" )) GamesInProgress.selectedClass = HeroClass.VAMPIRE;
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "oil|oilshop" )) GamesInProgress.selectedClass = HeroClass.ROGUE;
			if (!list.isEmpty() && list.get( 0 ).kind.matches( "arms|synth|relic|joseon" )) GamesInProgress.selectedClass = HeroClass.DUELIST;
			if (!list.isEmpty() && list.get( 0 ).kind.equals( "msub" )){ GamesInProgress.selectedClass = HeroClass.GAMBLER; openHero( HeroClass.GAMBLER ); AnotherMode.selected = true; }
			Dungeon.hero = null; Dungeon.daily = false; Dungeon.initSeed();
			InterlevelScene.mode = InterlevelScene.Mode.DESCEND;
			Game.switchScene( InterlevelScene.class );
			return;
		}
		if (spAt > 0 && !(auiPlay && !(Game.scene() instanceof GameScene))){ if (System.currentTimeMillis() < spAt) return; if (auiOn) auiStep(); else if (relOn) relStep(); else splashStep(); return; }
		if (menuAt > 0){ if (System.currentTimeMillis() < menuAt) return; shot( "menu", 9 ); if (++menuStage < 7){ menuAt = System.currentTimeMillis() + 4000;
			if (menuStage == 3) Game.scene().addToFront( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( menuCls ) ); else if (menuStage == 4){ Field f = com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo.class.getDeclaredField( "heroScroll" ); f.setAccessible( true ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane sp = (com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) f.get( anyWindow() ); log( "INFO 스크롤 " + (sp == null ? "없음" : sp.content().height() + "/" + sp.height()) ); if (sp != null) sp.scrollTo( 0, sp.content().height() - sp.height() ); }
			else if (menuStage == 5){ anyWindow().hide(); Gdx.graphics.setWindowedMode( 2000, 900 ); } else if (menuStage == 6){ AnotherMode.selected = false; ShatteredPixelDungeon.switchNoFade( com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class ); } else if (menuStage == 1) ShatteredPixelDungeon.switchNoFade( com.shatteredpixel.shatteredpixeldungeon.scenes.StartScene.class ); else { GamesInProgress.selectedClass = menuCls; openHero( menuCls ); AnotherMode.selected = true; ShatteredPixelDungeon.switchNoFade( com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class ); } } else finishAll(); return; }
		if (System.currentTimeMillis() - lastReal > 60000){
			lastReal = System.currentTimeMillis();
			log( "TIMEOUT 60s scene=" + Game.scene().getClass().getSimpleName() + " in " + cur() ); shot( "timeout", 1 ); try { String ac = ""; for (Actor q : Actor.all().toArray( new Actor[0] )) if (!(q instanceof Buff)) ac += " " + q.getClass().getSimpleName() + ":" + q.cooldown() + (q instanceof Mob ? "/" + ((Mob) q).state.getClass().getSimpleName() + buffsOf( (Mob) q ) : ""); log( "ACTORS " + Actor.now() + " |" + ac ); } catch (Throwable t){ log( "ACTORS ?? " + t ); }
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
		if (Game.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene && idx >= 0 && list.get( idx ).kind.equals( "champ" )){ if (surfaceAt < 5) surfaceAt = System.currentTimeMillis() + 2500; if (System.currentTimeMillis() > surfaceAt){ shot( "surface", 1 ); log( "CHAMP 지상 화면까지 감" ); finishAll(); } return; }
		if (Game.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene && idx >= 0 && list.get( idx ).kind.equals( "surf" )){
			lastReal = System.currentTimeMillis(); if (surfaceAt == 0) surfaceAt = lastReal + (surfI == 0 || surfI == 11 || surfI == 14 ? 6000 : 1800); if (lastReal < surfaceAt) return; shot( "s" + surfI, 1 ); surfaceAt = 0; surfI++;
			if (surfI == 11) Gdx.graphics.setWindowedMode( 2000, 900 ); if (surfI > 14 + 16 * 2){ finishAll(); return; } if (surfI > 14){ int w = surfI - 15; Dungeon.hero.heroClass = (HeroClass) Fuzz.WHO[w % 16][0]; Dungeon.hero.another = (Boolean) Fuzz.WHO[w % 16][1]; com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.served = w >= 16; Dungeon.hero.belongings.backpack.items.clear(); com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.setFriend( w % 2 == 0 ? PALS[w % 8] : null ); log( "SURF " + Dungeon.hero.heroClass + " " + Dungeon.hero.another ); Game.switchScene( com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene.class ); return; } com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.served = surfI > 12; if (surfI == 14) Gdx.graphics.setWindowedMode( 675, 1500 );
			com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.setFriend( surfI == 10 ? null : PALS[surfI % 8] );
			if (surfI == 8 || surfI == 13){ com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose r = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose(); r.upgrade( 10 ); Dungeon.hero.belongings.backpack.items.add( r ); }
			if (surfI == 9) Dungeon.hero.belongings.backpack.items.clear();
			Game.switchScene( com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene.class ); return;
		}
		if (Game.scene() instanceof AlchemyScene && idx >= 0 && list.get( idx ).kind.matches( "synth|relic|wands" )){ if (System.currentTimeMillis() < waitUntil) return; lastReal = System.currentTimeMillis(); potStep(); return; }
		if (Game.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.AmuletScene && idx >= 0 && list.get( idx ).kind.equals( "climb" )){ More.climbScene(); return; }
		if (Game.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.AmuletScene && idx >= 0 && list.get( idx ).kind.equals( "ending" )){ More.endingScene(); return; }
		if (!(Game.scene() instanceof GameScene)) return;
		if (live > 0){ Game.timeScale = slow; if (System.currentTimeMillis() >= live){ live = System.currentTimeMillis() + 90; shot( liveTag, liveMax ); } }
		Hero h = Dungeon.hero;
		if (h == null || Dungeon.level == null) return;
		if (leaving){
			if (idx == -1 && h.ready){ leaving = false; if (Dungeon.experiment) log( "DEV 시작 힘=" + h.STR + " 리모컨=" + h.belongings.getItem( DevRemote.class ) + " 소환 기기=" + h.belongings.getItem( DevSummoner.class ) ); next(); return; }
			if (idx >= 0 && Dungeon.depth == list.get( idx ).p && h.ready){ leaving = false; arrive(); }
			return;
		}
		Game.timeScale = live > 0 ? slow : holding || More.real ? 1f : 4f;
		if (holding) sample();
		if (System.currentTimeMillis() < waitUntil) return;
		if (h.sprite == null || Actor.processing() && !h.ready) return;
		if (!h.ready || h.curAction != null) return;
		step( h );
	}

	//밟은 코드 기록(JaCoCo)이 켜져 있으면 적어 두고 끝냄 — 봇은 halt로 끝나 저절로 적히지 않음
	//교착 위험: 그리는 스레드와 차례 스레드가 자물쇠를 서로 거꾸로 잡는 짝 (LockProbe — runfz.sh가 끼워 넣음)
	static void probe(){ try { final Thread draw = Thread.currentThread(); final Object stacks, state = Class.forName( "com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite$State" ); Field sf = com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText.class.getDeclaredField( "stacks" ); sf.setAccessible( true ); stacks = sf.get( null ); final Field gs = GameScene.class.getDeclaredField( "scene" ); gs.setAccessible( true ); final ArrayList<Field> gf = new ArrayList<>(); for (Field f : GameScene.class.getDeclaredFields()) if (com.watabou.noosa.Group.class.isAssignableFrom( f.getType() ) && !java.lang.reflect.Modifier.isStatic( f.getModifiers() )){ f.setAccessible( true ); gf.add( f ); }
		final Class wings = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BloodWings.class, crown = Class.forName( "com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.CrimsonCrown$Crown" );
		com.watabou.noosa.LockProbe.src = new com.watabou.noosa.LockProbe.Source(){
			public int who(){ Thread t = Thread.currentThread(); return t == draw ? 0 : t.getName().contains( "Actor" ) ? 1 : -1; }
			public String group( Object g ){ try { Object s = gs.get( null ); if (g == s) return "scene"; if (s != null) for (Field f : gf) if (f.get( s ) == g) return f.getName(); } catch (Throwable t){ } return "그룹 " + g.getClass().getName().replaceAll( ".*\\.", "" ); }
			public void held( ArrayList<String> out, Object self ){ try { Object s = gs.get( null ); if (s != null){ if (Thread.holdsLock( s )) out.add( "scene" ); for (Field f : gf){ Object g = f.get( s ); if (g != null && Thread.holdsLock( g )) out.add( f.getName() ); } } } catch (Throwable t){ }
				if (Thread.holdsLock( Actor.class )) out.add( "Actor.class" ); if (Thread.holdsLock( wings )) out.add( "BloodWings.class" ); if (Thread.holdsLock( crown )) out.add( "Crown.class" ); if (Thread.holdsLock( com.shatteredpixel.shatteredpixeldungeon.effects.EmoIcon.class )) out.add( "EmoIcon.class" ); if (Thread.holdsLock( state )) out.add( "State.class" ); if (Thread.holdsLock( com.shatteredpixel.shatteredpixeldungeon.effects.TargetedCell.cells )) out.add( "TargetedCell.cells" ); if (Thread.holdsLock( stacks )) out.add( "FloatingText.stacks" ); if (Thread.holdsLock( com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator.class )) out.add( "ActionIndicator.class" );
				Hero h = Dungeon.hero; boolean c = false, p = false; if (h != null){ c = Thread.holdsLock( h ); p = h.sprite != null && Thread.holdsLock( h.sprite ); } if (Dungeon.level != null) try { for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob m : Dungeon.level.mobs){ if (!c && Thread.holdsLock( m )) c = true; if (!p && m.sprite != null && Thread.holdsLock( m.sprite )) p = true; } } catch (Throwable t){ } if (c) out.add( "Char" ); if (p) out.add( "Sprite" ); } }; } catch (Throwable t){ log( "자물쇠 살핌 없음 " + t ); } }
	static void probed(){ try { for (String r : com.watabou.noosa.LockProbe.report()) if (!r.startsWith( "scene" )) System.out.println( "AP BUG 교착 위험 | " + r ); System.out.flush(); } catch (Throwable t){ } }
	static void stop( int code ){ probed(); try { Object g = Class.forName( "org.jacoco.agent.rt.RT" ).getMethod( "getAgent" ).invoke( null ); Class.forName( "org.jacoco.agent.rt.IAgent" ).getMethod( "dump", boolean.class ).invoke( g, false ); } catch (Throwable t){ } Runtime.getRuntime().halt( code ); }
	void finishAll(){ log( "DONE" ); System.out.flush(); AutoPlay.stop( 0 ); }

	void next(){
		if (idx >= 0){
			Sc s = list.get( idx );
			log( "END " + s.name + " turns=" + turns + " taken=" + taken + " maxHit=" + maxHit + " dodges=" + dodges + " trapped=" + trapped + " events=" + events );
		}
		idx++;
		if (idx >= list.size()){ finishAll(); return; }
		Sc s = list.get( idx );
		Hero h = Dungeon.hero;
		turns = shots = stuck = noBoss = taken = maxHit = trapped = dodges = tenguSeen = upStage = 0; lastHP = -1; seenBoss = false; endShot = false; giftState.clear(); events.clear(); marks.clear();
		Dungeon.challenges = (s.name.startsWith( "n" ) ? 0 : Challenges.INVERTED_DUNGEON) | (s.strong ? Challenges.STRONGER_BOSSES : 0);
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
		if (s.kind.matches( "magus|water|stars|manapot|mageelem|knight|twin|dev|key|lag|powers|omens|arts4|evo|market|foods|frag|rift|lantern" )){ log( "START " + s.name + " " + Dungeon.level.getClass().getSimpleName() + " 도전=" + Dungeon.challenges ); return; }
		int up = s.p / 3;
		MeleeWeapon w = s.p <= 6 ? new Sword() : s.p <= 11 ? new Longsword() : new Greatsword();
		Armor ar = s.p <= 6 ? new MailArmor() : s.p <= 11 ? new ScaleArmor() : new PlateArmor();
		w.level( up ); ar.level( up ); w.identify(); ar.identify();
		h.belongings.weapon = w; h.belongings.armor = ar;
		h.updateHT( false ); log( "START " + s.name + " 화면층=" + InvertedDungeon.floor( s.p ) + " level=" + Dungeon.level.getClass().getSimpleName() + " feel=" + Dungeon.level.feeling + " view=" + Dungeon.level.viewDistance + "/" + h.viewDistance + " lvl=" + h.lvl + " HT=" + h.HT + " +" + up );
		h.HT = h.HP = GOD; lastHP = GOD;
		Arrays.fill( Dungeon.level.mapped, true );
		if (s.kind.matches( "gift|early" )){
			HashMap<Class, Boolean> have = new HashMap<>();
			PathFinder.buildDistanceMap( h.pos, Dungeon.level.passable, 9 );
			ArrayList<Integer> cells = new ArrayList<>();
			for (int i = 0; i < PathFinder.distance.length; i++) if (PathFinder.distance[i] < 9 && PathFinder.distance[i] > 2 && Actor.findChar( i ) == null) cells.add( i );
			Random.shuffle( cells );
			Class[] kinds = s.p <= 5 ? new Class[]{ Succubus.class, Succubus.class, Eye.class, Eye.class, Scorpio.class, Acidic.class, RipperDemon.class, RipperDemon.class } : s.p <= 10 ? new Class[]{ Ghoul.class, Ghoul.class, Elemental.FireElemental.class, Elemental.FrostElemental.class, Elemental.ShockElemental.class, Elemental.ChaosElemental.class, Warlock.class, Monk.class, Golem.class } : s.p <= 20 ? new Class[]{ Skeleton.class, Thief.class, DM100.class, Guard.class, Necromancer.class, Bat.class } : new Class[]{ Rat.class, Rat.class, Rat.class, Snake.class, Gnoll.class, Gnoll.class, Swarm.class, Crab.class, Slime.class };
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
		if (s.kind.equals( "book" )) book( h );
		if (s.kind.equals( "fairy" )) fairy( h );
		if (s.kind.equals( "end" )) for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m.alignment == Char.Alignment.ENEMY) m.destroy();
	}

	//메마른 장미: +9 유령을 부르고 꽃잎으로 +10 → 모험가의 영혼. 대기·공격·이동·보호막·설명 창·사라짐·저장
	float slow = 1f; /* 찍는 동안의 시간 빠르기 */ long live = 0, surfaceAt = 0; String liveTag = ""; int liveMax = 0;
	com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose rose; com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero spirit; Mob dummy;
	void film( String tag, int max ){ liveTag = tag; liveMax = max; live = System.currentTimeMillis(); }
	void rose( Hero h ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		int w = Dungeon.level.width(), ht = Dungeon.level.height(); ox = Math.max( 7, Math.min( w - 8, h.pos % w ) ); oy = Math.max( 6, Math.min( ht - 7, h.pos / w ) );
		for (int x = -6; x <= 6; x++) for (int y = -5; y <= 5; y++) Level.set( at( x, y ), Math.abs( x ) == 6 || Math.abs( y ) == 5 ? Terrain.WALL : y < -1 && x < -2 ? Terrain.WATER : y < -1 && x > 0 ? Terrain.EMPTY_SP : Terrain.EMPTY );
		h.pos = at( 0, 0 ); h.sprite.place( h.pos ); Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); Dungeon.observe(); GameScene.updateFog();
		com.watabou.noosa.Camera.main.zoom( 7 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() );
		try { for (String n : new String[]{ "spawned", "given", "processed" }){ Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.class.getDeclaredField( n ); f.setAccessible( true ); f.setBoolean( null, true ); } 
			Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.class.getDeclaredField( "weapon" ); f.setAccessible( true ); f.set( null, null ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Ghost.Quest.armor = null; } catch (Exception e){ log( "QUEST " + e ); }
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

	//소환수 창·개발자 상자: 진짜 손가락처럼 화면을 눌러 보고, 글자가 칸을 넘는지 모든 종으로 검사, 유물 강화, 세로·가로 화면
	com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule vaultCap, tamerCap; Mob[] bm; boolean wideNow; int bs = 0;
	static final Class CHEST = com.shatteredpixel.shatteredpixeldungeon.items.DevChest.class;
	Mob summonOf( Class c, int lv, int stars, int skills, int uid ){
		Mob m = TamerPartner.create( c, lv, uid, null, false, null ); TamerPartner.Bond b = m.buff( TamerPartner.Bond.class ); b.stars = stars;
		for (TamerPartner.Skill k : TamerPartner.speciesOf( m ).uniques) if (b.skills.size() < skills) b.skills.add( k );
		b.refreshHT(); m.HP = m.HT; return m;
	}
	void book( Hero h ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		h.lvl = 28; h.belongings.weapon = new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome(); vaultCap = com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get();
		bm = new Mob[]{ summonOf( SummonMob.EarthLord.class, 2, 4, 0, 1 ), summonOf( SummonMob.Lunaris.class, 24, 5, 5, 2 ), summonOf( SummonMob.Goblin.class, 9, 2, 3, 3 ), summonOf( SummonMob.Minotaur.class, 16, 4, 4, 4 ), summonOf( SummonMob.Harpy.class, 5, 4, 1, 5 ) };
		int n = 0; for (int c : PathFinder.NEIGHBOURS8) if (n < 2 && Dungeon.level.passable[h.pos + c] && Actor.findChar( h.pos + c ) == null){ bm[n].pos = h.pos + c; bm[n].state = bm[n].PASSIVE; GameScene.add( bm[n] ); n++; }
		for (int i = 2; i < bm.length; i++) vaultCap.stored.add( bm[i] );
		bm[4].HP = 1; bm[1].HP = bm[1].HT / 3; TamerPartner.Bond b = bm[1].buff( TamerPartner.Bond.class ); b.activeCd = 12; b.exp = 40;
		tamerCap = new com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule();
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon gw2 = new Longsword(); gw2.enchant( new com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blazing() ); gw2.level( 2 ); Armor ga2 = new ScaleArmor(); ga2.inscribe( new com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.Obfuscation() ); ga2.level( 1 );
		Bundle g = new Bundle(); g.put( "weapon", gw2 ); g.put( "armor", ga2 ); Mob stm = TamerPartner.create( ArmoredStatue.class, 16, 11, null, false, g );
		Mob rat = TamerPartner.create( Rat.class, 3, 12, null, false, null ), gn = TamerPartner.create( Gnoll.class, 12, 13, null, true, null );
		tamerCap.stored.add( stm ); tamerCap.stored.add( rat ); tamerCap.stored.add( gn );
	}
	void open( com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule c, Mob m ) throws Exception { closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( c, m ) ); }
	com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock text( Group g, String t ) throws Exception {
		Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true );
		for (Object o : new ArrayList<Object>( (ArrayList) f.get( g ) )){
			if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock){ String v = ((com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock) o).text(); if (v != null && v.startsWith( t )) return (com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock) o; }
			else if (o instanceof Group){ com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock r = text( (Group) o, t ); if (r != null) return r; }
		}
		return null;
	}
	void press( com.watabou.noosa.Camera c, float x, float y, com.watabou.input.PointerEvent.Type t ){ com.watabou.utils.Point p = c.cameraToScreen( x, y ); com.watabou.input.PointerEvent.addPointerEvent( new com.watabou.input.PointerEvent( p.x, p.y, 0, t, com.watabou.input.PointerEvent.LEFT ) ); }
	void tapAt( float x, float y ) throws Exception { com.watabou.noosa.Camera c = top().camera; press( c, x, y, com.watabou.input.PointerEvent.Type.DOWN ); press( c, x, y, com.watabou.input.PointerEvent.Type.UP ); }
	void tap( String t ) throws Exception { com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock b = text( top(), t ); if (b == null){ log( "BOOK 못 찾음: " + t ); return; } tapAt( b.left() + b.width() / 2f, b.top() + b.height() / 2f ); }
	void slide( int which, float to ) throws Exception {
		ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar> bars = new ArrayList<>(); Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true ); for (Object o : (ArrayList) f.get( top() )) if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar) bars.add( (com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar) o );
		com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar s = bars.get( which ); com.watabou.noosa.Camera c = top().camera; float a = s.left() + 22, w = s.width() - 45, y = s.top() + 15; String log = "";
		press( c, a, y, com.watabou.input.PointerEvent.Type.DOWN ); for (int i = 1; i <= 5; i++) press( c, a + w * to * i / 5f, y + (i == 4 ? 60 : 0), com.watabou.input.PointerEvent.Type.DOWN ); press( c, a + w * to, y, com.watabou.input.PointerEvent.Type.UP );
	}
	String what() throws Exception { Window w = top(); if (w == null) return "창 없음"; String r = w.getClass().getSimpleName(); try { Field f = w.getClass().getDeclaredField( "m" ); f.setAccessible( true ); r += " " + ((Mob) f.get( w )).name(); } catch (NoSuchFieldException e){ } return r; }
	//창 안의 글자가 창·단추·칸을 넘는지
	void fits( Group g, float W, float H, String who, TreeMap<String, String> bad2 ) throws Exception {
		Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true );
		for (Object o : (ArrayList) f.get( g )){
			if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock){
				com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock t = (com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock) o; if (t.text() == null || t.text().isEmpty()) continue;
				float x0 = 0, x1 = W, y0 = 0, y1 = H; if (g instanceof com.watabou.noosa.ui.Component){ com.watabou.noosa.ui.Component c = (com.watabou.noosa.ui.Component) g; x0 = c.left(); x1 = c.right(); y0 = c.top(); y1 = c.bottom(); }
				if (t.left() < x0 - 0.6f || t.right() > x1 + 0.6f || t.top() < y0 - 1f || t.bottom() > y1 + 1f) bad2.put( t.text().replace( '\n', ' ' ), who + " " + t.left() + "~" + t.right() + " / " + x0 + "~" + x1 + " 세로 " + t.top() + "~" + t.bottom() + " / " + y0 + "~" + y1 );
			} else if (o instanceof Group) fits( (Group) o, W, H, who, bad2 );
		}
	}
	void fitAll() throws Exception {
		TreeMap<String, String> bad2 = new TreeMap<>(); int n = 0, tall = 0; String tallest = ""; Field wf = Window.class.getDeclaredField( "width" ), hf = Window.class.getDeclaredField( "height" ); wf.setAccessible( true ); hf.setAccessible( true );
		for (int t = 0; t < SummonMob.TIERS.length; t++) for (Class c : SummonMob.TIERS[t]) for (int k = 0; k < 2; k++){
			Mob m = summonOf( c, k == 0 ? 1 : 28, Math.min( 5, t + 1 ), k == 0 ? 0 : 5, 500 + n ); vaultCap.stored.add( m ); if (k == 1){ m.buff( TamerPartner.Bond.class ).activeCd = 88; m.buff( TamerPartner.Bond.class ).stars = Math.min( 5, t + 2 ); if (n % 3 == 0) m.HP = 1; }
			Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( vaultCap, m ); int hh = hf.getInt( w ); fits( w, wf.getInt( w ), hh, m.name(), bad2 ); if (hh > tall){ tall = hh; tallest = m.name(); } w.destroy();
			for (int e = 0; e < 2; e++){ Window q = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndTeach( vaultCap, m, e == 1 ); fits( q, wf.getInt( q ), hf.getInt( q ), m.name() + " 배우기", bad2 ); q.destroy(); }
			vaultCap.stored.remove( m ); n++;
		}
		log( "FIT " + (wideNow ? "가로" : "세로") + " 창 " + n + "개, 가장 높은 창 " + tall + " (" + tallest + ") / 화면 " + PixelScene.uiCamera.width + "x" + PixelScene.uiCamera.height + ", 넘친 글자 " + bad2.size() );
		for (Map.Entry<String, String> e : bad2.entrySet()) System.out.println( "   넘침 [" + e.getKey() + "] " + e.getValue() );
	}
	void chestAt( String cat ) throws Exception { closeAll(); Class w = Class.forName( CHEST.getName() + "$WndDevChest" ); int i = 0, at = 0; for (com.shatteredpixel.shatteredpixeldungeon.journal.Catalog c : com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.values()){ if (((ArrayList) call( null, CHEST, "itemClasses", new Class[]{ com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.class }, c )).isEmpty()) continue; if (c.name().equals( cat )) at = i; i++; }
		Field f = w.getDeclaredField( "catIdx" ); f.setAccessible( true ); f.setInt( null, at ); f = w.getDeclaredField( "page" ); f.setAccessible( true ); f.setInt( null, 0 ); GameScene.show( (Window) w.getDeclaredConstructor().newInstance() ); }
	void bag( String t ){ String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : Dungeon.hero.belongings) if (!(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag) && !i.isEquipped( Dungeon.hero )) r += " [" + i.title() + " 단계" + i.level() + "]"; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : Dungeon.level.heaps.valueList()) for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : hp.items) r += " 바닥[" + i.title() + "]"; log( "CHEST " + t + r ); }
	void bookStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; bs++; int k = 0; if (bs > 1) shot( (wideNow ? "land" : "port") + (bs < 10 ? "0" : "") + bs, 1 );
		if (h.HP < h.HT) h.HP = h.HT;
		if (bs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil = System.currentTimeMillis() + 5000; return; }
		if (bs == ++k){ log( "세로 " + Gdx.graphics.getWidth() + "x" + Gdx.graphics.getHeight() + " " + PixelScene.uiCamera.width + "x" + PixelScene.uiCamera.height ); ArrayList<Mob> on = TamerPartner.activePartners(); for (Mob m : on) if (m.buff( TamerPartner.Bond.class ).stars == 5) bm[1] = m; else bm[0] = m; open( vaultCap, bm[0] ); return; }
		if (bs == ++k){ tap( "배우기" ); return; }
		if (bs == ++k){ log( "BOOK 배우기 → " + what() ); tap( "돌아가기" ); return; }
		if (bs == ++k){ log( "BOOK 돌아가기 → " + what() ); tap( "+ 빈 칸" ); return; }
		if (bs == ++k){ log( "BOOK 빈 칸 → " + what() ); open( vaultCap, bm[0] ); return; }
		if (bs == ++k){ Field wf = Window.class.getDeclaredField( "width" ); wf.setAccessible( true ); tapAt( wf.getInt( top() ) - 9, 7 ); return; }
		if (bs == ++k){ log( "BOOK 다음 → " + what() ); open( vaultCap, bm[1] ); return; }
		if (bs == ++k){ tap( bm[1].buff( TamerPartner.Bond.class ).skills.get( 2 ).title() ); return; }
		if (bs == ++k){ log( "BOOK 기술 칸 → " + what() ); top().hide(); com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock t = text( top(), "목록" ); tapAt( t.right() + 17, 7 ); return; }
		if (bs == ++k){ log( "BOOK i → " + what() ); open( vaultCap, bm[2] ); return; }
		if (bs == ++k){ tap( "진화" ); return; }
		if (bs == ++k){ log( "BOOK 진화 → " + what() ); open( vaultCap, bm[2] ); return; }
		if (bs == ++k){ tap( "3성 승급" ); return; }
		if (bs == ++k){ log( "BOOK 승급 → " + what() ); open( vaultCap, bm[3] ); return; }
		if (bs == ++k){ tap( "역소환" ); return; }
		if (bs == ++k){ log( "BOOK 역소환 → " + what() ); open( vaultCap, bm[4] ); return; }
		if (bs == ++k){ tap( "목록" ); return; }
		if (bs == ++k){ log( "BOOK 목록 → " + what() ); open( tamerCap, tamerCap.stored.get( 0 ) ); return; }
		if (bs == ++k){ TamerPartner.Bond b = tamerCap.stored.get( 0 ).buff( TamerPartner.Bond.class ); tap( com.shatteredpixel.shatteredpixeldungeon.messages.Messages.titleCase( b.gearWeapon().title() ) ); return; }
		if (bs == ++k){ log( "BOOK 장비 → " + what() ); open( tamerCap, tamerCap.stored.get( 1 ) ); return; }
		if (bs == ++k){ open( tamerCap, tamerCap.stored.get( 2 ) ); return; }
		if (bs == ++k){ tap( "놓아주기" ); return; }
		if (bs == ++k){ log( "BOOK 놓아주기 → " + what() ); closeAll(); fitAll();
			com.shatteredpixel.shatteredpixeldungeon.messages.Messages.setup( Languages.ENGLISH ); log( "영어" ); fitAll(); open( vaultCap, bm[1] ); com.shatteredpixel.shatteredpixeldungeon.messages.Messages.setup( Languages.KOREAN ); return; }
		if (bs == ++k){ open( vaultCap, bm[0] ); return; }
		if (bs == ++k){ tap( "들여보내기" ); return; }
		if (bs == ++k){ log( "BOOK 들여보내기 → 책 속=" + vaultCap.stored.contains( bm[0] ) + " 창=" + what() ); open( vaultCap, bm[0] ); return; }
		if (bs == ++k){ tap( "꺼내기" ); return; }
		if (bs == ++k){ ArrayList<Mob> on = TamerPartner.activePartners(); log( "BOOK 꺼내기 → 책 속=" + vaultCap.stored.contains( bm[0] ) + " 나와 있는 수=" + on.size() + " " + on.contains( bm[0] ) );
			Mob foe = new Rat(); foe.HT = foe.HP = 500; for (int c : PathFinder.NEIGHBOURS8) if (Dungeon.level.passable[bm[0].pos + c] && Actor.findChar( bm[0].pos + c ) == null){ foe.pos = bm[0].pos + c; break; } GameScene.add( foe ); dummy = foe; open( vaultCap, bm[0] ); return; }
		if (bs == ++k){ tap( "고유기" ); waitUntil += 1500; return; }
		if (bs == ++k){ log( "BOOK 고유기 → 대기 " + bm[0].buff( TamerPartner.Bond.class ).activeCd + "턴, 적 체력 " + dummy.HP + "/500" ); dummy.die( null ); return; }
		if (bs == ++k){ for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings.backpack.items.toArray( new com.shatteredpixel.shatteredpixeldungeon.items.Item[0] )) if (!(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag)) i.detachAll( h.belongings.backpack ); chestAt( "ARTIFACTS" ); return; }
		if (bs == ++k){ slide( 1, 0.7f ); return; }
		if (bs == ++k){ tap( "메마른 장미" ); return; }
		if (bs == ++k){ tap( "자연의 샌들" ); return; }
		if (bs == ++k){ tap( "불안정한 마법책" ); return; }
		if (bs == ++k){ bag( "유물 +7:" ); chestAt( "TRINKETS" ); return; }
		if (bs == ++k){ chestAt( "POTIONS" ); return; }
		if (bs == ++k){ slide( 0, 0.36f ); return; }
		if (bs == ++k){ tap( "+" ); return; }
		if (bs == ++k){ tap( "치유 물약" ); return; }
		if (bs == ++k){ bag( "물약:" ); chestAt( "MELEE_WEAPONS" ); return; }
		if (bs == ++k){ slide( 1, 1f ); return; }
		if (bs == ++k){ tap( "단검" ); return; }
		if (bs == ++k){ bag( "무기 +20:" );
			for (Object c : (ArrayList) call( null, CHEST, "itemClasses", new Class[]{ com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.class }, com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.ARTIFACTS )){
				String r = ""; for (int lv = 0; lv <= 20; lv += lv < 10 ? 1 : 10){ h.belongings.backpack.items.clear(); { Class<?> pk = Class.forName( CHEST.getName() + "$Pick" ); java.lang.reflect.Constructor<?> pc = pk.getDeclaredConstructors()[0]; pc.setAccessible( true ); call( null, CHEST, "give", new Class[]{ pk, int.class, int.class }, pc.newInstance( c, null ), 1, lv ); } com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact a = null; for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings.backpack.items) if (i.getClass() == c) a = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) i;
					if (a != null){ Bundle b = new Bundle(); b.put( "a", a ); com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact a2 = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) b.get( "a" ); r += " " + lv + "→+" + a.visiblyUpgraded() + (a2.visiblyUpgraded() == a.visiblyUpgraded() && a2.image() == a.image() ? "" : "(저장 뒤 다름)"); a.info(); } }
				System.out.println( "   유물 " + ((Class) c).getSimpleName() + r ); }
			return; }
		if (bs == ++k){ if (wideNow){ next(); return; } closeAll(); wideNow = true; Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil = System.currentTimeMillis() + 5000; return; }
		if (bs == ++k){ h = Dungeon.hero; log( "가로 " + Gdx.graphics.getWidth() + "x" + Gdx.graphics.getHeight() + " " + PixelScene.landscape() ); for (Mob m : TamerPartner.activePartners()) if (m.buff( TamerPartner.Bond.class ).stars == 5) bm[1] = m; else bm[0] = m; open( vaultCap, bm[0] ); return; }
		if (bs == ++k){ open( vaultCap, bm[1] ); return; }
		if (bs == ++k){ open( vaultCap, bm[2] ); return; }
		if (bs == ++k){ open( tamerCap, tamerCap.stored.get( 0 ) ); return; }
		if (bs == ++k){ chestAt( "ARTIFACTS" ); return; }
		if (bs == ++k){ closeAll(); fitAll(); return; }
		next();
	}

	//시작 층: 텅 빈 보스방(막힌 계단 안내 · 위 계단으로 나가기) → 지옥 네 층마다 악마 소환수 하나씩인지 여러 번 만들어 셈 → 초반 몹 능력 수치
	static void scene( Object sc ) throws Exception { Field f = GameScene.class.getDeclaredField( "scene" ); f.setAccessible( true ); f.set( null, sc ); }

	//보스 층의 두 계단: 들어온 자리·올라가는 계단이 지금 닿는지
	void room( Level l, int from, String when ){
		int w = l.width(); PathFinder.buildDistanceMap( from, l.passable ); int e = l.exit(), d = PathFinder.distance[e], near = Integer.MAX_VALUE;
		for (int n : PathFinder.NEIGHBOURS8) near = Math.min( near, PathFinder.distance[e + n] );
		String key = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : l.heaps.valueList()) if (hp.peek() instanceof com.shatteredpixel.shatteredpixeldungeon.items.keys.Key) key += " 열쇠=" + hp.peek().getClass().getSimpleName() + "@" + hp.pos % w + "," + hp.pos / w + (PathFinder.distance[hp.pos] < Integer.MAX_VALUE ? " 닿음" : " 안 닿음");
		log( "ROOM " + when + " 뒤집힘=" + l.reversed + " 들어온 자리=" + l.entrance() % w + "," + l.entrance() / w + " 지형 " + l.map[l.entrance()] + " 올라갈 계단=" + e % w + "," + e / w + " 지형 " + l.map[e] + " 거리=" + (d == Integer.MAX_VALUE ? "막힘" : d) + " 둘레=" + (near == Integer.MAX_VALUE ? "막힘" : near) + " 누름=" + (l.getTransition( e ) != null) + " 잠김=" + l.locked + key );
	}
	int upStage = 0;

	//상점: 왕의 방 뒤뜰의 수수께끼의 무언가 → 16층 상인 → 퀘스트를 마치고 돌아오면 임프 → 처음부터 임프, 그리고 임프 퀘스트가 나오는 층·보스 층 여러 번 만들어 보기
	int hs = 0;
	com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper keeper(){ for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper) return (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper) m; return null; }
	void stand( Hero h, int pos, int dist ){ Level l = Dungeon.level; PathFinder.buildDistanceMap( pos, l.passable ); int b = -1; for (int i = 0; i < l.length(); i++) if (PathFinder.distance[i] == dist && Actor.findChar( i ) == null && l.heaps.get( i ) == null && (b == -1 || i > b)) b = i; if (b != -1){ h.pos = b; h.sprite.place( b ); } Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); }
	void shopLog( String when ) throws Exception {
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper k = keeper(); String it = ""; int wands = 0;
		for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : Dungeon.level.heaps.valueList()) if (hp.type == com.shatteredpixel.shatteredpixeldungeon.items.Heap.Type.FOR_SALE){ com.shatteredpixel.shatteredpixeldungeon.items.Item i = hp.peek(); boolean wa = i instanceof com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand; if (wa) wands++; it += " / " + i.title() + (wa ? "(+" + i.level() + " 저주=" + i.cursed + ")" : "") + " " + com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper.sellPrice( i ); }
		log( "SHOP " + when + " 화면층=" + InvertedDungeon.floor() + " " + (k == null ? "상인 없음" : k.getClass().getSimpleName() + " '" + k.name() + "' " + k.pos % Dungeon.level.width() + "," + k.pos / Dungeon.level.width()) + " 막대=" + wands + it );
		if (k != null) System.out.println( "   설명 " + k.description().replace( '\n', ' ' ) + "\n   말 " + k.chatText().replace( '\n', ' ' ) );
	}
	void to( int depth, boolean fresh ){
		if (fresh) Dungeon.generatedLevels.remove( (Integer) depth );
		Level.beforeTransition(); InterlevelScene.mode = InterlevelScene.Mode.RETURN; InterlevelScene.returnDepth = depth; InterlevelScene.returnBranch = 0; InterlevelScene.returnPos = -1; Game.switchScene( InterlevelScene.class ); waitUntil += 6000;
	}
	void quest( boolean done ) throws Exception { for (String n : new String[]{ "spawned", "given", "completed" }){ Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Imp.Quest.class.getDeclaredField( n ); f.setAccessible( true ); f.set( null, done ); } }
	void shopStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 1200; hs++; int k = 0; Level l = Dungeon.level;
		if (hs > 1 && hs < 40) shot( "h" + (hs < 10 ? "0" : "") + hs, 1 );
		if (hs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (hs == ++k){ com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); shopLog( "왕의 방" ); for (int i = 0; i < 6; i++) System.out.println( "   말 " + keeper().chatText().replace( '\n', ' ' ) ); return; }
		if (hs == ++k){ stand( h, keeper().pos, 3 ); h.rest( false ); h.next(); waitUntil += 2500; return; }
		if (hs == ++k){ keeper().interact( h ); return; }
		if (hs == ++k){ tap( Messages.get( keeper(), "talk" ) ); return; }
		if (hs == ++k){ closeAll(); com.watabou.noosa.Camera.main.zoom( 2 ); return; }
		if (hs == ++k){ quest( false ); to( 10, true ); return; }
		if (hs == ++k){ shopLog( "퀘스트 전" ); stand( h, keeper().pos, 3 ); return; }
		if (hs == ++k){ to( 9, true ); return; }
		if (hs == ++k){ quest( true ); to( 10, false ); return; }
		if (hs == ++k){ shopLog( "퀘스트 뒤 다시 옴" ); stand( h, keeper().pos, 3 ); return; }
		if (hs == ++k){ h.rest( false ); h.next(); return; }
		if (hs == ++k){ keeper().interact( h ); return; }
		if (hs == ++k){ tap( Messages.get( keeper(), "talk" ) ); return; }
		if (hs == ++k){ closeAll(); to( 9, false ); return; }
		if (hs == ++k){ to( 10, true ); return; }
		if (hs == ++k){ shopLog( "퀘스트 뒤 처음 옴" ); return; }
		if (hs == ++k){ to( 15, true ); return; }
		if (hs == ++k){ shopLog( "" ); to( 20, true ); return; }
		if (hs == ++k){ shopLog( "" );
			int d0 = Dungeon.depth; Level keep = Dungeon.level; Object live = Game.scene(); long s0 = Dungeon.seed; Routes.Caves c0 = Routes.caves; scene( null );
			int[] at = new int[11]; int both = 0;
			for (int i = 0; i < 40; i++){ quest( false ); Dungeon.seed = 500 + i * 31; for (int d = 7; d <= 10; d++){ Dungeon.depth = d; Dungeon.level = null; Level q = new com.shatteredpixel.shatteredpixeldungeon.levels.CityLevel(); q.create(); int imp = 0, shop = 0; for (Mob m : q.mobs){ if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Imp) imp++; if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper) shop++; } at[d] += imp; if (shop != (d == 10 ? 1 : 0)) both++; } }
			log( "QUEST 40번: 임프 퀘스트 화면 19/18/17/16층=" + at[7] + "/" + at[8] + "/" + at[9] + "/" + at[10] + " 상점 수가 틀린 층=" + both );
			for (int p : new int[]{ 6, 11, 16, 21 }) for (Routes.Caves c : p == 11 ? Routes.Caves.values() : new Routes.Caves[]{ null }){
				int ok = 0, n = 30; String err = "";
				for (int i = 0; i < n; i++){ Dungeon.seed = 900 + i * 53; Dungeon.depth = p; Dungeon.level = null; if (c != null) Routes.caves = c;
					Level q = p == 6 ? new CityBossLevel() : p == 16 ? new PrisonBossLevel() : p == 21 ? new com.shatteredpixel.shatteredpixeldungeon.levels.SewerBossLevel() : c == Routes.Caves.GNOLL_EMPIRE ? new com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpireBossLevel() : c == Routes.Caves.VAMPIRE_CASTLE ? new VampireCastleBossLevel() : new CavesBossLevel();
					try { q.create(); Dungeon.level = q; PathFinder.buildDistanceMap( q.entrance(), q.passable ); boolean open = PathFinder.distance[q.exit()] < Integer.MAX_VALUE && q.getTransition( q.exit() ) != null, good = q.reversed && !open && q.passable[q.entrance()] && q.getTransition( q.entrance() ) != null;
						for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : q.heaps.valueList()) if (hp.peek() instanceof com.shatteredpixel.shatteredpixeldungeon.items.keys.Key && PathFinder.distance[hp.pos] == Integer.MAX_VALUE){ good = false; err = "열쇠에 못 감 씨앗 " + Dungeon.seed; }
						for (Mob m : q.mobs) if (Char.hasProp( m, Char.Property.BOSS ) && PathFinder.distance[m.pos] == Integer.MAX_VALUE){ boolean r = false; for (int x : PathFinder.NEIGHBOURS8) r |= PathFinder.distance[m.pos + x] < Integer.MAX_VALUE; if (!r){ good = false; err = "보스에 못 감 씨앗 " + Dungeon.seed; } }
						if (p == 21 && PathFinder.distance[q.exit()] == Integer.MAX_VALUE){ good = false; err = "구 층 길 끊김 씨앗 " + Dungeon.seed; }
						if (good) ok++; if (i == 0) room( q, q.entrance(), "만듦 " + p + " " + c ); }
					catch (Throwable e){ err = e.toString() + " " + e.getStackTrace()[0]; } }
				log( "GEN 진행도 " + p + " " + c + " 정상 " + ok + "/" + n + " " + err ); }
			Dungeon.seed = s0; Dungeon.depth = d0; Dungeon.level = keep; Routes.caves = c0; PathFinder.setMapSize( keep.width(), keep.height() ); scene( live ); finishAll(); return; }
		finishAll();
	}

	//도박사 '운명의 동전': 고르지 않고 닫기 → 던지기(맞힘·틀림 모두 볼 때까지) → 도는 중 뒤로 가기 → 확률·버프·손해 셈 → 예전 저장(룰렛) → 처치 시 연장 → 슬롯머신 단추 → 영어·가로 화면
	int cs = 0, tries = 0; boolean sawWin, sawLose; com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor ca; com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.FateCoin fc;
	String coinState( Hero h ){ String b = ""; for (Buff f : h.buffs()) if (f instanceof CoinFlip.Boon) b += " " + ((CoinFlip.Boon) f).name() + ((CoinFlip.Boon) f).cooldown(); Barrier ba = h.buff( Barrier.class ); return "충전 " + ca.charge + " 체력 " + h.HP + "/" + h.HT + " 금화 " + Dungeon.gold + " 보호막 " + (ba == null ? 0 : ba.shielding()) + " 버프" + b; }
	void coinReset( Hero h ){ ca.charge = 100; h.HP = h.HT; Dungeon.gold = 1234; for (Buff f : h.buffs().toArray( new Buff[0] )) if (f instanceof CoinFlip.Boon || f instanceof Barrier) f.detach(); }
	static Bundle again( Bundle b, String... swap ) throws Exception { String t = b.toString(); for (int i = 0; i < swap.length; i += 2) t = t.replace( swap[i], swap[i + 1] ); return Bundle.read( new java.io.ByteArrayInputStream( t.getBytes( "UTF-8" ) ) ); }
	void coinFits( String when ) throws Exception { Window w = top(); Field fw = Window.class.getDeclaredField( "width" ), fh = Window.class.getDeclaredField( "height" ); fw.setAccessible( true ); fh.setAccessible( true ); int ww = fw.getInt( w ), hh = fh.getInt( w ); TreeMap<String, String> bad2 = new TreeMap<>(); fits( w, ww, hh, when, bad2 ); log( "COIN 창 " + when + " " + ww + "x" + hh + " 화면 " + PixelScene.uiCamera.width + "x" + PixelScene.uiCamera.height + " 넘침=" + bad2 ); }
	void coinStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; cs++; int k = 0;
		if (cs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (cs == ++k){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
			ca = com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor.upgrade( h, new PlateArmor() ); h.belongings.armor = ca;
			h.armorAbility = fc = new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.FateCoin(); Talent.initArmorTalents( h ); h.updateHT( true ); coinReset( h );
			GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoArmorAbility( HeroClass.GAMBLER, fc ) ); return; }
		if (cs == ++k){ shot( "info", 1 ); System.out.println( "   설명 " + fc.desc().replace( '\n', ' ' ) ); closeAll(); fc.use( ca, h ); return; }
		if (cs == ++k){ shot( "choose", 1 ); coinFits( "고르기" ); film( "idle", 8 ); waitUntil += 2500; return; }
		if (cs == ++k){ live = 0; top().onBackPressed(); log( "COIN 고르지 않고 닫음 → " + coinState( h ) ); return; }
		if (cs == ++k){ fc.use( ca, h ); return; }
		if (cs == ++k){ film( tries == 0 ? "fly" : "fly" + tries, 40 ); tap( tries % 2 == 0 ? "앞면" : "뒷면" ); waitUntil = System.currentTimeMillis() + 2600; return; }
		if (cs == ++k){ live = 0; boolean won = text( top(), "앞면! 적중" ) != null || text( top(), "뒷면! 적중" ) != null; shot( won ? "win" : "lose", 2 ); coinFits( won ? "맞힘" : "틀림" ); log( "COIN 던짐 " + (tries % 2 == 0 ? "앞면" : "뒷면") + " " + (won ? "맞힘" : "틀림") + " → " + coinState( h ) ); if (won) sawWin = true; else sawLose = true; return; }
		if (cs == ++k){ tap( "닫기" ); return; }
		if (cs == ++k){ log( "COIN 닫은 뒤 창=" + (top() == null ? "없음" : top().getClass().getSimpleName()) + " 다음 행동 가능=" + h.ready ); coinReset( h ); if ((!sawWin || !sawLose) && ++tries < 14) cs = 5; else if (tries == 0) tries = 1; return; }
		if (cs == ++k){ fc.use( ca, h ); return; }
		if (cs == ++k){ tap( "앞면" ); waitUntil = System.currentTimeMillis() + 60; return; }
		if (cs == ++k){ String b0 = coinState( h ); Field st = top().getClass().getDeclaredField( "state" ); st.setAccessible( true ); b0 = st.get( top() ) + " " + b0; top().onBackPressed(); log( "COIN 도는 중 뒤로 가기: " + b0 + " → 창=" + (top() == null ? "없음" : top().getClass().getSimpleName()) + " " + coinState( h ) ); return; }
		if (cs == ++k){ if (top() != null) top().onBackPressed(); log( "COIN 결과 뒤 뒤로 가기 창=" + (top() == null ? "없음" : top().getClass().getSimpleName()) ); return; }
		if (cs == ++k){
			LinkedHashMap<Talent, Integer> t4 = h.talents.get( 3 );
			for (int p = 0; p <= 4; p++){
				for (Talent t : fc.talents()) t4.put( t, p );
				int n = 40000, ok = 0, extra = 0, bad3 = 0; for (int i = 0; i < n; i++) if (CoinFlip.toss( h, CoinFlip.Face.HEADS ) == CoinFlip.Face.HEADS) ok++;
				TreeMap<String, Integer> got = new TreeMap<>();
				for (int i = 0; i < 300; i++){ coinReset( h ); CoinFlip.Face f = i % 2 == 0 ? CoinFlip.Face.HEADS : CoinFlip.Face.TAILS; ArrayList<String> w = CoinFlip.win( h, f ); if (w.size() == 3) extra++; if (new HashSet<String>( w ).size() != w.size()) bad3++; int side = 0; for (String x : w) for (CoinFlip.Kind q : CoinFlip.Kind.values()) if (x.startsWith( "_" + q.title() + "_" )){ got.merge( (f == CoinFlip.Face.HEADS ? "앞:" : "뒤:") + q.title(), 1, Integer::sum ); if (q.face == f) side++; } if (side < 2) bad3++; }
				log( "COIN 특성 " + p + "점: 맞힐 확률 " + ok * 100f / n + "% 버프 셋 " + extra / 3f + "% 잘못 " + bad3 + " 충전 " + fc.chargeUse( h ) + " " + got );
			}
			String lo = ""; for (int hp : new int[]{ h.HT, 5, 2, 1 }) for (int g : new int[]{ 1234, 7, 0 }){ h.HP = hp; Dungeon.gold = g; CoinFlip.lose( h ); lo += " (" + hp + "," + g + ")→(" + h.HP + "," + Dungeon.gold + ")"; } log( "COIN 틀림 (체력,금화) 최대 " + h.HT + ":" + lo );
			coinReset( h ); Mob rat = new Rat(); rat.pos = h.pos + 1; CoinFlip.win( h, CoinFlip.Face.HEADS ); String b0 = coinState( h ); CoinFlip.onEnemySlain( rat ); log( "COIN 렛 잇 라이드 4점: " + b0 + " → " + coinState( h ) );
			int atk = 0, base = 0; coinReset( h ); for (int i = 0; i < 4000; i++) base += CoinFlip.onAttackProc( h, null, 10 ); Buff.prolong( h, CoinFlip.Power.class, 20f ); for (int i = 0; i < 4000; i++) atk += CoinFlip.onAttackProc( h, null, 10 ); log( "COIN 맹공 배율 " + atk / (float) base );
			Bundle b = new Bundle(); b.put( "a", fc ); b.put( "p", Buff.affect( h, CoinFlip.Swift.class ) ); b.put( "o", new CoinFlip() ); Talent.storeTalentsInBundle( b, h );
			Bundle old = again( b, "gambler.FateCoin", "gambler.FateRoulette", "buffs.CoinFlip", "buffs.RouletteSpins", "LOADED_COIN", "LOADED_WHEEL" ); String raw = old.toString();
			for (Talent t : fc.talents()) t4.put( t, 0 ); Talent.restoreTalentsFromBundle( old, h );
			log( "COIN 예전 저장: 룰렛 이름 들어 있음=" + (raw.contains( "FateRoulette" ) && raw.contains( "RouletteSpins$Swift" ) && raw.contains( "LOADED_WHEEL" )) + " → 기술 " + old.get( "a" ).getClass().getSimpleName() + " 버프 " + old.get( "p" ).getClass().getSimpleName() + " " + old.get( "o" ).getClass().getSimpleName() + " 특성 " + t4 );
			com.shatteredpixel.shatteredpixeldungeon.ui.GameLog.wipe(); coinReset( h ); return; }
		if (cs == ++k){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSlots( Buff.affect( h, HighRollerSlots.class ) ) ); return; }
		if (cs == ++k){ shot( "slots", 1 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( HeroClass.GAMBLER ) ); return; }
		if (cs == ++k){ closeAll(); SPDSettings.language( Languages.ENGLISH ); Messages.setup( Languages.ENGLISH ); fc.use( ca, h ); return; }
		if (cs == ++k){ shot( "en", 1 ); coinFits( "영어 고르기" ); tap( "Tails" ); waitUntil += 2000; return; }
		if (cs == ++k){ shot( "en", 2 ); coinFits( "영어 결과" ); closeAll(); Messages.setup( Languages.KOREAN ); SPDSettings.language( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (cs == ++k){ h = Dungeon.hero; for (LinkedHashMap<Talent, Integer> tt : h.talents) for (Talent t : tt.keySet().toArray( new Talent[0] )) if (t == Talent.DOUBLE_DOWN) tt.put( t, 4 ); fc.use( (com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor) h.belongings.armor, h ); return; }
		if (cs == ++k){ shot( "land", 1 ); coinFits( "가로" ); tap( "앞면" ); waitUntil += 2000; return; }
		if (cs == ++k){ shot( "land", 2 ); coinFits( "가로 결과" ); closeAll(); return; }
		next();
	}

	//마스터의 전직: 가면 창 → 칩 슈터(칩 여섯 색 쏘기·자신에게, 도탄·거스름돈, 퀵슬롯 두 번 눌러 겨누기, 칩 없음, 저장) → 극한의 승부사(확률·특성·창) → 예전 전직 저장 → 영어·가로
	int ms = 0, mc = 0; Mob mt, mt2; com.shatteredpixel.shatteredpixeldungeon.items.ChipCase cc; String mb;
	LuckyChips lc( Hero h ){ return h.buff( LuckyChips.class ); }
	void nextChip( com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.Chip c ) throws Exception { Method m = cc.getClass().getDeclaredMethod( "load", com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.Chip.class ); m.setAccessible( true ); m.invoke( cc, c ); }
	String buffsOf( Char c ){ String b = ""; for (Buff f : c.buffs()) if (!(f instanceof LuckyChips) && f.icon() != 127) b += " " + f.name() + (f instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChipBoon ? ":" + ((com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChipBoon) f).left() : ""); return b; }
	String mstate( Hero h ){ int gold = 0; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : q.items) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.Gold) gold += i.quantity(); return "칩 " + lc( h ).chips + " 표적 " + mt.HP + "/" + mt.HT + " 거리 " + Dungeon.level.distance( h.pos, mt.pos ) + buffsOf( mt ) + " | 둘째 " + mt2.HP + "/" + mt2.HT + " | 영웅 " + h.HP + "/" + h.HT + " 보호막 " + h.shielding() + buffsOf( h ) + " | 바닥 금화 " + gold; }
	void mreset( Hero h, int hp ){
		for (Mob q : new Mob[]{ mt, mt2 }) if (q != null){ q.destroy(); if (q.sprite != null) q.sprite.killAndErase(); }
		for (Buff f : h.buffs().toArray( new Buff[0] )) if (f instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChipBoon || f instanceof Barrier) f.detach();
		int w = Dungeon.level.width(); int[] at = null;
		for (int c = 0; c < Dungeon.level.length() && at == null; c++) for (int d : new int[]{ 1, -1, w, -w }){ boolean ok = true; for (int i = 0; i <= 7 && ok; i++){ int q = c + d * i; ok = q > 0 && q < Dungeon.level.length() && Dungeon.level.passable[q] && Dungeon.level.map[q] != Terrain.DOOR && Dungeon.level.insideMap( q ); } int side = c + d * 3 + (Math.abs( d ) == 1 ? w : 1); if (ok && Dungeon.level.passable[side]){ at = new int[]{ c, c + d * 3, side }; break; } }
		h.pos = at[0]; h.sprite.place( h.pos ); h.HP = h.HT;
		mt = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Monk(); mt2 = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Monk();
		mt.pos = at[1]; mt2.pos = at[2]; for (Mob q : new Mob[]{ mt, mt2 }){ q.HT = q.HP = hp; q.state = q.PASSIVE; GameScene.add( q ); }
		Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( mt.sprite.center() );
	}
	void tal( Hero h, Talent t, int p ){ h.talents.get( 2 ).put( t, p ); }
	void rolls( Hero h, String tag ){
		LuckyChips st = lc( h ); int n = 200000; int[] c = new int[7]; int extra = 0, bad4 = 0; st.pity5 = st.pity4 = st.threes = 0;
		HashSet<String> four = new HashSet<>(); for (Class<?> x : com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.FOUR_GEAR) four.add( x.getSimpleName() ); for (Class<?> x : com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.MASTER_FOUR) four.add( x.getSimpleName() );
		for (int i = 0; i < n; i++){ com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Result q = com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.roll( st, com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner.TABLE ); c[q.stars]++; if (q.stars == 3 && q.item.quantity() > 1) extra++; if (four.contains( q.item.getClass().getSimpleName() )) bad4++; }
		log( "MSUB 뽑기 " + tag + " " + n + "회: 6성 " + c[6] * 100f / n + "% 5성 " + c[5] * 100f / n + "% 4성 " + c[4] * 100f / n + "% 3성 " + c[3] * 100f / n + "% · 3성 둘 묶음 " + extra * 100f / Math.max( 1, c[3] ) + "% · 섞인 4성 장비 " + bad4 );
		st.pity5 = st.pity4 = st.threes = 0;
	}
	void msubStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; ms++; int k = 0; com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.Chip[] all = com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.Chip.values();
		if (ms == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (ms == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.lvl = 20; h.updateHT( true ); log( "MSUB 마스터=" + AnotherMode.isMaster( h ) + " 칩 " + lc( h ).chips ); com.shatteredpixel.shatteredpixeldungeon.items.TengusMask tm = new com.shatteredpixel.shatteredpixeldungeon.items.TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (ms == ++k){ shot( "mask", 1 ); coinFits( "전직 고르기" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.GAMBLER, HeroSubClass.CHIP_SHOOTER ) ); return; }
		if (ms == ++k){ shot( "info", 1 ); coinFits( "칩 슈터 설명" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.GAMBLER, HeroSubClass.EDGE_GAMBLER ) ); return; }
		if (ms == ++k){ shot( "info", 2 ); coinFits( "극한의 승부사 설명" ); closeAll(); com.shatteredpixel.shatteredpixeldungeon.items.TengusMask tm = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.TengusMask.class ); tm.execute( h, "WEAR" ); return; }
		if (ms == ++k){ tap( text( top(), "_칩 슈터_" ) != null ? "_칩 슈터_" : "칩 슈터" ); return; }
		if (ms == ++k){ shot( "sure", 1 ); tap( "예, 결정했습니다" ); waitUntil += 1500; return; }
		if (ms == ++k){ if (h.subClass == HeroSubClass.NONE){ log( "MSUB 창으로 못 고름 → 직접" ); closeAll(); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.TengusMask.class ).choose( HeroSubClass.CHIP_SHOOTER ); waitUntil += 1500; } return; }
		if (ms == ++k){ closeAll(); cc = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.class ); log( "MSUB 전직=" + h.subClass + " 케이스=" + (cc != null) + " 퀵슬롯=" + Dungeon.quickslot.getSlot( cc ) + " 칩 " + lc( h ).chips + " 행동 " + cc.actions( h ) + " 특성 " + h.talents.get( 2 ) ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, cc ) ); return; }
		if (ms == ++k){ shot( "item", 1 ); coinFits( "칩 케이스" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndChips( cc ) ); return; }
		if (ms == ++k){ shot( "chips", 1 ); coinFits( "칩 목록" ); closeAll(); return; }
		if (ms == ++k){ mreset( h, 400 ); lc( h ).chips = 50; nextChip( all[mc] ); return; }
		if (ms == ++k){ mb = mstate( h ); film( "shoot" + mc, 6 ); cc.execute( h, "SHOOT" ); GameScene.handleCell( mt.pos ); waitUntil += 1300; return; }
		if (ms == ++k){ live = 0; log( "MSUB 쏘기 " + all[mc].title() + ": " + mb + "  →  " + mstate( h ) + " 다음=" + cc.next() ); if (++mc < all.length) ms -= 3; else mc = 0; return; }
		if (ms == ++k){ mreset( h, 400 ); lc( h ).chips = 50; h.HP = h.HT / 2; nextChip( all[mc] ); return; }
		if (ms == ++k){ mb = mstate( h ); film( "self" + mc, 5 ); cc.execute( h, "SHOOT" ); GameScene.handleCell( h.pos ); waitUntil += 700; return; }
		if (ms == ++k){ live = 0; log( "MSUB 자신 " + all[mc].title() + ": " + mb + "  →  " + mstate( h ) ); if (mc == all.length - 1){ log( "MSUB 금 칩 배율: 피해 " + com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArcanaBuff.damageMult( h ) + " 받는 피해 " + com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArcanaBuff.takenMult( h ) + " 명중 " + com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArcanaBuff.accuracyMult( h ) + " 회피 " + com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArcanaBuff.evasionMult( h ) ); shot( "buffs", 1 ); } if (++mc < all.length) ms -= 3; else mc = 0; return; }
		//쉬면 버프가 줄고 초록 칩이 회복하는지
		if (ms == ++k){ h.HP = h.HT / 2; mb = mstate( h ); for (int i = 0; i < 5; i++){ } h.rest( false ); return; }
		if (ms == ++k){ if (++mc < 6){ ms--; h.rest( false ); return; } mc = 0; log( "MSUB 여섯 턴 쉼: " + mb + "  →  " + mstate( h ) ); return; }
		//특성 3점: 도탄·거스름돈·두둑한 밑천
		if (ms == ++k){ tal( h, Talent.CHANGE_BACK, 3 ); tal( h, Talent.RICOCHET, 3 ); tal( h, Talent.DEEP_POCKETS, 3 ); mreset( h, 400 ); lc( h ).chips = 50; nextChip( all[1] ); return; }
		if (ms == ++k){ mb = mstate( h ); film( "rico", 10 ); cc.execute( h, "SHOOT" ); GameScene.handleCell( mt.pos ); waitUntil += 2200; return; }
		if (ms == ++k){ live = 0; log( "MSUB 도탄 3점: " + mb + "  →  " + mstate( h ) ); mreset( h, 1 ); lc( h ).chips = 50; nextChip( all[1] ); return; }
		if (ms == ++k){ cc.execute( h, "SHOOT" ); GameScene.handleCell( mt.pos ); waitUntil += 2200; return; }
		if (ms == ++k){ log( "MSUB 거스름돈 3점: 칩 50 → " + lc( h ).chips + " (둘 다 쓰러짐 " + !mt.isAlive() + " " + !mt2.isAlive() + ", 처치 칩 포함) 기다림=" + h.ready ); mreset( h, 400 ); nextChip( all[0] ); return; }
		if (ms == ++k){ cc.execute( h, "SHOOT" ); GameScene.handleCell( h.pos ); waitUntil += 900; return; }
		if (ms == ++k){ log( "MSUB 두둑한 밑천 3점 흰 칩: " + mstate( h ) ); mreset( h, 400 ); nextChip( all[2] ); QuickSlotButton.target( mt ); return; }
		if (ms == ++k){ Field f = QuickSlotButton.class.getDeclaredField( "instance" ), g = QuickSlotButton.class.getDeclaredField( "slot" ); f.setAccessible( true ); g.setAccessible( true ); Object b = ((Object[]) f.get( null ))[Dungeon.quickslot.getSlot( cc )], o = g.get( b ); Method m = o.getClass().getDeclaredMethod( "onClick" ); m.setAccessible( true ); mb = mstate( h ); m.invoke( o ); shot( "aim", 1 ); m.invoke( o ); waitUntil += 2000; return; }
		if (ms == ++k){ log( "MSUB 퀵슬롯 두 번: " + mb + "  →  " + mstate( h ) ); lc( h ).chips = 0; int hp = mt.HP; cc.execute( h, "SHOOT" ); log( "MSUB 칩 없음: 겨누는 중=" + GameScene.cancel() + " 표적 그대로=" + (mt.HP == hp) );
			lc( h ).chips = 7; nextChip( all[4] ); Bundle b = new Bundle(); b.put( "c", cc ); b.put( "l", lc( h ) ); b.put( "r", Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChipBoon.Red.class ) ); Bundle b2 = again( b ); com.shatteredpixel.shatteredpixeldungeon.items.ChipCase c2 = (com.shatteredpixel.shatteredpixeldungeon.items.ChipCase) b2.get( "c" ); log( "MSUB 저장: 다음 칩 " + c2.next() + " 그림 " + (c2.image() == cc.image()) + " 칩 " + ((LuckyChips) b2.get( "l" )).chips + " 버프 " + b2.get( "r" ).getClass().getSimpleName() ); return; }
		if (ms == ++k){ int[] n = new int[all.length]; for (int i = 0; i < 100000; i++) n[com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.Chip.roll().ordinal()]++; log( "MSUB 칩 색 비율 " + Arrays.toString( n ) );
			String d = ""; for (int l : new int[]{ 6, 12, 20, 30 }){ int o = h.lvl; h.lvl = l; d += " " + l + "레벨 " + com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.minDamage( h ) + "~" + com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.maxDamage( h ); h.lvl = o; } log( "MSUB 칩 피해" + d );
			rolls( h, "칩 슈터(원래 확률)" );
			//극한의 승부사
			for (Talent t : new Talent[]{ Talent.CHANGE_BACK, Talent.RICOCHET, Talent.DEEP_POCKETS }) h.talents.get( 2 ).remove( t );
			h.subClass = HeroSubClass.NONE; int before = lc( h ).chips; new com.shatteredpixel.shatteredpixeldungeon.items.TengusMask().collect(); com.shatteredpixel.shatteredpixeldungeon.items.TengusMask tm = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.TengusMask.class ); tm.execute( h, "WEAR" ); closeAll(); tm.choose( HeroSubClass.EDGE_GAMBLER ); log( "MSUB 전직=" + h.subClass + " 칩 " + before + " → " + lc( h ).chips + " 특성 " + h.talents.get( 2 ) ); waitUntil += 1200; return; }
		if (ms == ++k){
			rolls( h, "극한 0점" ); tal( h, Talent.GRAINS_TO_MOUNTAIN, 3 ); for (int p = 1; p <= 3; p++){ tal( h, Talent.CLIFF_EDGE, p ); rolls( h, "극한 벼랑 끝 " + p + "점" ); } tal( h, Talent.HOUSE_MASTER, 3 ); rolls( h, "극한 + 하우스 마스터 3점" ); tal( h, Talent.HOUSE_MASTER, 0 );
			tal( h, Talent.STAR_MAJESTY, 3 ); com.shatteredpixel.shatteredpixeldungeon.items.Item w0 = h.belongings.weapon, a0 = h.belongings.armor; String d = "MSUB 별의 위광 3점: 없음 " + MasterTalents.starMajesty( h );
			h.belongings.weapon = (com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon) com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.legend( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.LEGENDS[0] ); d += " 6성 무기 " + MasterTalents.starMajesty( h ); h.belongings.armor = (com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor) com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.gear5( com.shatteredpixel.shatteredpixeldungeon.items.armor.PokerFace.class ); d += " +5성 갑옷 " + MasterTalents.starMajesty( h ); h.belongings.weapon = (com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon) w0; h.belongings.armor = (com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor) a0; log( d );
			h.talents.get( 1 ).put( Talent.WINNERS_GRACE, 2 ); h.HP = 1; com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Result q = new com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Result(); q.stars = 5; MasterTalents.onPulled( h, new ArrayList<>( Arrays.asList( q ) ) ); log( "MSUB 승자의 여유 2점 5성: 체력 1 → " + h.HP + "/" + h.HT );
			String miss = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner bn : com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner.values()) if (Messages.get( com.shatteredpixel.shatteredpixeldungeon.windows.WndGacha.class, "note_" + bn.name().toLowerCase() ).contains( "NO TEXT" )) miss += " " + bn; log( "MSUB 빠진 배너 안내:" + miss );
			lc( h ).chips = 60; lc( h ).threes = 23; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGacha( lc( h ) ) ); return; }
		if (ms == ++k){ shot( "gacha", 1 ); coinFits( "뽑기" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGachaInfo( lc( h ).themeSlots()[0] ) ); return; }
		if (ms == ++k){ shot( "rates", 1 ); closeAll(); h.HP = h.HT; ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Result> res = lc( h ).pull( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner.TABLE, 10 ); String st = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Result q : res) st += " " + q.stars + ":" + q.item.title(); log( "MSUB 10회 뽑기" + st + " 이어진 3성 " + lc( h ).threes ); waitUntil += 1500; return; }
		if (ms == ++k){ Bundle b = new Bundle(); h.storeInBundle( b ); Hero o = new Hero(); Bundle b2 = again( b, "EDGE_GAMBLER", "FATE_DEALER", "CLIFF_EDGE", "CARD_COUNTING", "GRAINS_TO_MOUNTAIN", "BONUS_CARD", "STAR_MAJESTY", "REGULAR_CUSTOMER" ); log( "MSUB 예전 저장(마스터 + 운명의 딜러): 전직 이름 " + b2.toString().contains( "FATE_DEALER" ) );
			HeroSubClass was = h.subClass; h.subClass = HeroSubClass.FATE_DEALER; rolls( h, "예전 전직 운명의 딜러(원래 확률)" ); h.subClass = was;
			SPDSettings.language( Languages.ENGLISH ); Messages.setup( Languages.ENGLISH ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.GAMBLER, HeroSubClass.CHIP_SHOOTER ) ); return; }
		if (ms == ++k){ shot( "en", 1 ); coinFits( "영어 칩 슈터" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndChips( cc ) ); return; }
		if (ms == ++k){ shot( "en", 2 ); coinFits( "영어 칩 목록" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.GAMBLER, HeroSubClass.EDGE_GAMBLER ) ); return; }
		if (ms == ++k){ shot( "en", 3 ); coinFits( "영어 극한" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGacha( lc( h ) ) ); return; }
		if (ms == ++k){ shot( "en", 4 ); coinFits( "영어 뽑기" ); closeAll(); Messages.setup( Languages.KOREAN ); SPDSettings.language( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (ms == ++k){ h = Dungeon.hero; cc = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.class ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndChips( cc ) ); return; }
		if (ms == ++k){ shot( "land", 1 ); coinFits( "가로 칩 목록" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.GAMBLER, HeroSubClass.CHIP_SHOOTER ) ); return; }
		if (ms == ++k){ shot( "land", 2 ); coinFits( "가로 칩 슈터" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGacha( lc( h ) ) ); return; }
		if (ms == ++k){ shot( "land", 3 ); coinFits( "가로 뽑기" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( HeroClass.GAMBLER ) ); return; }
		if (ms == ++k){ closeAll(); return; }
		next();
	}

	//사냥꾼 투척수: 가면 창 → 등록할 수 있는 것·없는 것 → 배율 셈 → 슬롯 창 → 퀵슬롯으로 던지기·줍기 → 장착한 채 던지기 → 횃불 묶음 → 되돌려 잡기 → 그 밖의 물건·물약 속성 → 저장 → 영어·가로
	int ts = 0, tc = 0; ThrowerBelt tb; String t0; com.shatteredpixel.shatteredpixeldungeon.items.Item tSword, tArmor, tTorch, tWand;
	<T extends com.shatteredpixel.shatteredpixeldungeon.items.Item> T give( T it ){ it.identify( false ); it.collect(); return it; }
	String tstate( Hero h ){ String fl = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : q.items) if (Dungeon.level.distance( q.pos, h.pos ) <= 8 && !(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.Gold)) fl += " " + i.name() + "@" + Dungeon.level.distance( q.pos, mt.pos ); String qs = ""; for (int i = 0; i < 6; i++){ com.shatteredpixel.shatteredpixeldungeon.items.Item q = Dungeon.quickslot.getItem( i ); qs += q == null ? " -" : " " + q.name() + "x" + q.quantity(); } return "표적 " + mt.HP + "/" + mt.HT + buffsOf( mt ) + " | 바닥" + fl + " | 퀵슬롯" + qs + " | 슬롯 " + tb.used(); }
	void pickAll( Hero h ){ for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList().toArray( new com.shatteredpixel.shatteredpixeldungeon.items.Heap[0] )) if (Dungeon.level.distance( q.pos, h.pos ) <= 8 && q.type == com.shatteredpixel.shatteredpixeldungeon.items.Heap.Type.HEAP) while (!q.isEmpty()){ com.shatteredpixel.shatteredpixeldungeon.items.Item i = q.pickUp(); i.collect(); } }
	void toss( Hero h, com.shatteredpixel.shatteredpixeldungeon.items.Item i ){ i.setCurrent( h ); i.cast( h, mt.pos ); }
	void treset( Hero h ){ mreset( h, 400 ); mt.defenseSkill = 0; mt2.destroy(); if (mt2.sprite != null) mt2.sprite.killAndErase(); for (com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob b : Dungeon.level.blobs.values()) b.fullyClear(); }
	void throwStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; ts++; int k = 0;
		if (ts == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (ts == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.lvl = 20; h.STR = 20; h.updateHT( true );
			give( new com.shatteredpixel.shatteredpixeldungeon.items.bags.MagicalHolster() ); com.shatteredpixel.shatteredpixeldungeon.items.TengusMask tm = new com.shatteredpixel.shatteredpixeldungeon.items.TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (ts == ++k){ shot( "mask", 1 ); coinFits( "전직 고르기" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.HUNTRESS, HeroSubClass.THROWER ) ); return; }
		if (ts == ++k){ shot( "info", 1 ); coinFits( "투척수 설명" ); closeAll(); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.TengusMask.class ).execute( h, "WEAR" ); return; }
		if (ts == ++k){ tap( text( top(), "_투척수_" ) != null ? "_투척수_" : "투척수" ); return; }
		if (ts == ++k){ tap( "예, 결정했습니다" ); waitUntil += 1500; return; }
		if (ts == ++k){ closeAll(); tb = ThrowerBelt.of( h ); log( "THROW 전직=" + h.subClass + " 버튼=" + (com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator.action == tb) + " 특성 " + h.talents.get( 2 ) );
			tSword = give( new Sword().upgrade( 3 ) ); tArmor = give( new PlateArmor() ); tTorch = give( new com.shatteredpixel.shatteredpixeldungeon.items.Torch().quantity( 2 ) ); tWand = give( new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile() );
			com.shatteredpixel.shatteredpixeldungeon.items.Item[] test = { tSword, tArmor, new com.shatteredpixel.shatteredpixeldungeon.items.Ankh(), tWand, new com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfMight(), new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HornOfPlenty(), new com.shatteredpixel.shatteredpixeldungeon.items.Stylus(), tTorch, ThrowerBelt.bow(), new com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.ThrowingKnife(), new com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing(), new com.shatteredpixel.shatteredpixeldungeon.items.food.Food(), new com.shatteredpixel.shatteredpixeldungeon.plants.Firebloom.Seed() };
			String e = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : test) e += " " + i.name() + "=" + (ThrowerBelt.canRegister( h, i ) ? "가능" : "불가"); log( "THROW 등록" + e );
			double a = 0, b = 0; com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow bow = ThrowerBelt.bow(); for (int i = 0; i < 200000; i++){ a += bow.damageRoll( h ); b += new com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.HurledItem( tSword ).damageRoll( h ); } String hv = ""; for (int p1 = 1; p1 <= 3; p1++){ tal( h, Talent.HEFTY_THROW, p1 ); hv += " " + ThrowerBelt.mult( tSword ); } tal( h, Talent.HEFTY_THROW, 0 );
			log( "THROW 활 평균 " + a / 200000 + " 등록 평균 " + b / 200000 + " 배율 " + b / a + " · 묵직한 투척 +3 검" + hv );
			tb.doAction(); return; }
		if (ts == ++k){ shot( "belt", 1 ); coinFits( "빈 슬롯 창" ); tap( "빈 슬롯" ); return; }
		if (ts == ++k){ log( "THROW 빈 슬롯 누름 → " + what() ); shot( "pick", 1 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, tSword ) ); return; }
		if (ts == ++k){ shot( "item", 1 ); coinFits( "아이템 창" ); tap( "투척 등록" ); return; }
		if (ts == ++k){ closeAll(); tb.register( tArmor ); tb.register( tTorch ); boolean four = tb.register( tWand ); log( "THROW 등록 셋=" + tb.used() + " 넷째=" + four + " 검 바로 쓰기=" + tSword.quickAction() + " 막대=" + tWand.quickAction() ); QuickSlotButton.set( 3, tSword ); QuickSlotButton.set( 4, tTorch ); treset( h ); tb.doAction(); return; }
		if (ts == ++k){ shot( "belt", 2 ); coinFits( "찬 슬롯 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (ts == ++k){ shot( "bag", 1 ); closeAll(); t0 = tstate( h ); film( "sword", 8 ); QuickSlotButton.target( mt ); Field f = QuickSlotButton.class.getDeclaredField( "instance" ), g = QuickSlotButton.class.getDeclaredField( "slot" ); f.setAccessible( true ); g.setAccessible( true ); Object b = ((Object[]) f.get( null ))[3], o = g.get( b ); Method m = o.getClass().getDeclaredMethod( "onClick" ); m.setAccessible( true ); m.invoke( o ); m.invoke( o ); waitUntil += 1800; return; }
		if (ts == ++k){ live = 0; log( "THROW 퀵슬롯으로 검: " + t0 + "  →  " + tstate( h ) ); tb.doAction(); return; }
		if (ts == ++k){ shot( "belt", 3 ); coinFits( "던져 둔 슬롯 창" ); closeAll(); pickAll( h ); log( "THROW 주운 뒤: " + tstate( h ) + " 등록됨=" + ThrowerBelt.registered( Dungeon.quickslot.getItem( 3 ) ) + " 같은 검=" + (Dungeon.quickslot.getItem( 3 ) == tSword) ); treset( h ); ((com.shatteredpixel.shatteredpixeldungeon.items.EquipableItem) tSword).doEquip( h ); QuickSlotButton.set( 3, tSword ); waitUntil += 1500; return; }
		if (ts == ++k){ t0 = "장착=" + tSword.isEquipped( h ) + " " + tstate( h ); toss( h, tSword ); waitUntil += 2500; return; }
		if (ts == ++k){ log( "THROW 장착한 검: " + t0 + "  →  손=" + h.belongings.weapon() + " " + tstate( h ) ); pickAll( h ); log( "THROW 주운 뒤 퀵슬롯: " + tstate( h ) ); treset( h ); return; }
		if (ts == ++k){ t0 = tstate( h ); film( "armor", 8 ); toss( h, tArmor ); waitUntil += 1800; return; }
		if (ts == ++k){ live = 0; log( "THROW 갑옷: " + t0 + "  →  " + tstate( h ) ); pickAll( h ); treset( h ); toss( h, Dungeon.quickslot.getItem( 4 ) ); waitUntil += 1500; return; }
		if (ts == ++k){ log( "THROW 횃불 한 개째: " + tstate( h ) ); toss( h, Dungeon.quickslot.getItem( 4 ) ); waitUntil += 1500; return; }
		if (ts == ++k){ log( "THROW 횃불 두 개째: " + tstate( h ) ); for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList().toArray( new com.shatteredpixel.shatteredpixeldungeon.items.Heap[0] )) if (q.peek() instanceof com.shatteredpixel.shatteredpixeldungeon.items.Torch && Dungeon.level.distance( q.pos, h.pos ) <= 8) q.destroy(); com.shatteredpixel.shatteredpixeldungeon.items.Item nt = give( new com.shatteredpixel.shatteredpixeldungeon.items.Torch() ); log( "THROW 새 횃불을 주우면 이어서 등록=" + ThrowerBelt.registered( nt ) + " " + tstate( h ) );
			tal( h, Talent.RETURNING_GRIP, 3 ); int back = 0, hit = 0; for (int i = 0; i < 400; i++){ mt.HP = mt.HT; com.shatteredpixel.shatteredpixeldungeon.items.Item one = tArmor.detach( h.belongings.backpack ); int hp = mt.HP; if (ThrowerBelt.hurl( h, one, mt.pos )) back++; else one.collect(); if (mt.HP < hp) hit++; } log( "THROW 되돌려 잡기 3점: 400번 가운데 " + back + "번 돌아옴 (다친 " + hit + "번)" ); treset( h ); return; }
		if (ts == ++k){ tal( h, Talent.RETURNING_GRIP, 3 ); film( "back", 10 ); toss( h, tArmor ); waitUntil += 2200; return; }
		if (ts == ++k){ live = 0; log( "THROW 되돌려 잡기 한 번: " + tstate( h ) + " 갑옷 가방에=" + h.belongings.backpack.contains( tArmor ) ); tal( h, Talent.RETURNING_GRIP, 0 ); pickAll( h ); treset( h ); return; }
		//투척 무기가 아닌 물건
		com.shatteredpixel.shatteredpixeldungeon.items.Item[] junk = { new com.shatteredpixel.shatteredpixeldungeon.items.food.Food(), new com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing(), new com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfFrost(), new com.shatteredpixel.shatteredpixeldungeon.plants.Swiftthistle.Seed(), new com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.ThrowingKnife() };
		if (ts == ++k){ t0 = tstate( h ); film( "junk" + tc, 6 ); give( junk[tc] ); toss( h, h.belongings.getItem( junk[tc].getClass() ) ); waitUntil += 1500; return; }
		if (ts == ++k){ live = 0; log( "THROW 그 밖의 물건 " + junk[tc].name() + ": " + t0 + "  →  " + tstate( h ) ); pickAll( h ); treset( h ); if (++tc < junk.length) ts -= 2; return; }
		if (ts == ++k){
			String el = ""; for (Class<?> c : new Class<?>[]{ com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfStrength.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfMindVision.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfFrost.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfLiquidFlame.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfToxicGas.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHaste.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfInvisibility.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfLevitation.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfParalyticGas.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfPurity.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfExperience.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.UnstableBrew.class }){ com.shatteredpixel.shatteredpixeldungeon.items.potions.Potion q = (com.shatteredpixel.shatteredpixeldungeon.items.potions.Potion) com.watabou.utils.Reflection.newInstance( c ); el += " " + q.trueName() + "=" + ThrowerBelt.elementOf( q ).title(); } log( "THROW 물약 속성:" + el );
			double a = 0, b1 = 0; com.shatteredpixel.shatteredpixeldungeon.items.Item food = new com.shatteredpixel.shatteredpixeldungeon.items.food.Food(); com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow bow = ThrowerBelt.bow(); mt.HT = mt.HP = 9000000; for (int i = 0; i < 60000; i++) a += bow.damageRoll( h ); String ex = ""; for (int p1 = 0; p1 <= 3; p1++){ tal( h, Talent.ANYTHING_FLIES, p1 ); int hp = mt.HP; for (int i = 0; i < 300; i++) ThrowerBelt.extraHit( h, food, mt.pos ); ex += " " + (hp - mt.HP) / 300.0 / (a / 60000); } tal( h, Talent.ANYTHING_FLIES, 0 ); log( "THROW 추가 피해 / 활 평균 (0~3점):" + ex );
			Bundle b = new Bundle(); b.put( "t", tb ); b.put( "s", tSword ); Bundle b2 = again( b ); ThrowerBelt t2 = (ThrowerBelt) b2.get( "t" ); com.shatteredpixel.shatteredpixeldungeon.items.Item s2 = (com.shatteredpixel.shatteredpixeldungeon.items.Item) b2.get( "s" ); log( "THROW 저장: 칸 " + t2.used() + " 모습 " + t2.shown( 0 ) + " 검 번호 " + s2.throwId + "=" + tSword.throwId );
			treset( h ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, tSword ) ); return; }
		if (ts == ++k){ shot( "item", 2 ); tap( "등록 해제" ); log( "THROW 등록 해제: 칸 " + tb.used() + " 퀵슬롯 비움=" + (Dungeon.quickslot.getItem( 3 ) == null) + " 바로 쓰기=" + tSword.quickAction() ); tb.register( tWand ); log( "THROW 막대 등록 뒤 바로 쓰기=" + tWand.quickAction() ); return; }
		if (ts == ++k){ closeAll(); SPDSettings.language( Languages.ENGLISH ); Messages.setup( Languages.ENGLISH ); tb.doAction(); return; }
		if (ts == ++k){ shot( "en", 1 ); coinFits( "영어 슬롯 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.HUNTRESS, HeroSubClass.THROWER ) ); return; }
		if (ts == ++k){ shot( "en", 2 ); coinFits( "영어 투척수" ); closeAll(); Messages.setup( Languages.KOREAN ); SPDSettings.language( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (ts == ++k){ h = Dungeon.hero; ThrowerBelt.of( h ).doAction(); return; }
		if (ts == ++k){ shot( "land", 1 ); coinFits( "가로 슬롯 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.HUNTRESS, HeroSubClass.THROWER ) ); return; }
		if (ts == ++k){ shot( "land", 2 ); coinFits( "가로 투척수" ); closeAll(); return; }
		next();
	}

	//사냥꾼의 활: 전직하면 알림 → 활 창의 변형 단추 → 묻는 창(그대로 둔다·변형한다) → 전직마다 능력 셈 → 30레벨 진화 → 관통·치명타·저격수 표식·저장 → 영어·가로
	int ws = 0, bc = 0; com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow bw; Mob[] row3; String b0;
	static final HeroSubClass[] BS = { HeroSubClass.SNIPER, HeroSubClass.WARDEN, HeroSubClass.THROWER };
	void setForm( Object f ) throws Exception { Field q = com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.class.getDeclaredField( "form" ); q.setAccessible( true ); q.set( bw, f ); for (String n : new String[]{ "powerHinted", "evolveHinted" }){ q = com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.class.getDeclaredField( n ); q.setAccessible( true ); q.setBoolean( bw, false ); } }
	String bstate( Hero h ){ return bw.form() + " '" + bw.name() + "' +" + bw.level() + " 피해 " + bw.min() + "~" + bw.max() + " 힘 보너스 " + bw.strBonus( h ) + " 치명타 " + bw.critChance( h ) + " 행동 " + bw.actions( h ) + " 그림 " + bw.image(); }
	//영웅 옆으로 늘어선 원숭이 셋 (dx,dy 방향으로 2·3·5칸)
	boolean line3( Hero h, int[] d ){ if (row3 != null) for (Mob m : row3){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } row3 = null; int w = Dungeon.level.width(); int[] at = Math.max( Math.abs( d[0] ), Math.abs( d[1] ) ) > 1 ? new int[]{ 1, 2, 3 } : new int[]{ 2, 3, 5 }; int reach = at[2] + 1;
		for (int base = 0; base < Dungeon.level.length(); base++){ boolean ok = true; for (int i = 0; i <= reach && ok; i++){ int c = base + i * (d[0] + d[1] * w); ok = c > w && c < Dungeon.level.length() - w && Dungeon.level.passable[c] && !Dungeon.level.solid[c] && !Dungeon.level.pit[c] && Dungeon.level.map[c] != Terrain.DOOR && (i == 0 || Actor.findChar( c ) == null); } if (!ok || (Actor.findChar( base ) != null && Actor.findChar( base ) != h)) continue;
			h.pos = base; h.sprite.place( base ); row3 = new Mob[3]; for (int i = 0; i < 3; i++){ Mob m = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Monk(); m.pos = base + at[i] * (d[0] + d[1] * w); m.HT = m.HP = 400; m.state = m.PASSIVE; GameScene.add( m ); m.defenseSkill = 0; row3[i] = m; } Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); return true; } return false; }
	String hp3(){ return row3[0].HP + " " + row3[1].HP + " " + row3[2].HP; }
	void bowStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; ws++; int k = 0;
		if (ws == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (ws == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.lvl = 12; h.STR = 14; h.updateHT( true ); bw = ThrowerBelt.bow(); log( "BOW 처음 " + bstate( h ) );
			com.shatteredpixel.shatteredpixeldungeon.items.TengusMask tm = new com.shatteredpixel.shatteredpixeldungeon.items.TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (ws == ++k){ closeAll(); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.TengusMask.class ).choose( HeroSubClass.SNIPER ); waitUntil += 1500; return; }
		if (ws == ++k){ if (bc > 0){ h.subClass = BS[bc]; setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SPIRIT ); com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.hint( h ); com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.hint( h ); } shot( "hint", 3 ); log( "BOW 전직 " + BS[bc] + ": " + bstate( h ) ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "win", 3 ); coinFits( "활 창 " + BS[bc] ); tap( "변형" ); return; }
		if (ws == ++k){ shot( "ask", 3 ); coinFits( "변형 묻는 창 " + BS[bc] ); tap( "그대로 둔다" ); return; }
		if (ws == ++k){ log( "BOW 그대로 둔다 → " + bw.form() ); closeAll(); bw.execute( h, "TRANSFORM" ); return; }
		if (ws == ++k){ tap( "변형한다" ); film( "turn" + bc, 4 ); waitUntil += 900; return; }
		if (ws == ++k){ live = 0; closeAll(); log( "BOW 변형한다 → " + bstate( h ) + " 되풀이 막힘=" + !bw.canTransform( h ) ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "after", 3 ); coinFits( "변형한 활 창 " + BS[bc] ); closeAll(); mreset( h, 400 ); mt.defenseSkill = 20; mt.HT = mt.HP = 9000000; mt2.destroy(); if (mt2.sprite != null) mt2.sprite.killAndErase(); mt.sprite.visible = false;
			int n = 4000, dbl = 0, root = 0, grow = 0; int pos = mt.pos, w = Dungeon.level.width();
			if (BS[bc] != HeroSubClass.THROWER) for (int i = 0; i < (BS[bc] == HeroSubClass.WARDEN ? 1500 : n); i++){ for (int c : PathFinder.NEIGHBOURS9) if (Dungeon.level.passable[pos + c]) Dungeon.level.map[pos + c] = Terrain.EMPTY; int d = bw.proc( h, mt, 100 ); if (d == 200) dbl++; if (mt.buff( Roots.class ) != null){ root++; mt.buff( Roots.class ).detach(); } boolean g = false; for (int c : PathFinder.NEIGHBOURS9) g |= Dungeon.level.map[pos + c] != Terrain.EMPTY && Dungeon.level.passable[pos + c]; if (g) grow++; }
			for (int c : PathFinder.NEIGHBOURS9) if (Dungeon.level.passable[pos + c]) Level.set( pos + c, Terrain.EMPTY ); GameScene.updateMap();
			int t = Dungeon.level.map[h.pos]; Dungeon.level.map[h.pos] = Terrain.EMPTY; float d1 = bw.delayFactor( h ); Dungeon.level.map[h.pos] = Terrain.GRASS; float d2 = bw.delayFactor( h ); Dungeon.level.map[h.pos] = t;
			mt.state = mt.HUNTING; Field es = Mob.class.getDeclaredField( "enemySeen" ); es.setAccessible( true ); es.setBoolean( mt, true ); int a1 = 0, a2 = 0; for (int i = 0; i < 40000; i++) if (Char.hit( h, mt, false )) a1++; Buff.prolong( mt, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bullseye.class, 10f ); for (int i = 0; i < 40000; i++) if (Char.hit( h, mt, false )) a2++; mt.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bullseye.class ).detach(); double av = 0; for (int i = 0; i < 100000; i++) av += bw.damageRoll( h );
			log( "BOW 셈 " + bw.form() + ": 치명타 " + dbl + "/" + n + " 속박 " + root + " 생장 " + grow + " (/1500) · 쏘는 시간 맨땅 " + d1 + " 풀 " + d2 + " · 명중 " + a1 / 400f + "% → 표적지 " + a2 / 400f + "% · 평균 피해 " + av / 100000 ); mt.state = mt.PASSIVE; mt.sprite.visible = true; mt.HP = mt.HT = 400; mt.defenseSkill = 0; return; }
		if (ws == ++k){ film( "shot" + bc, 6 ); QuickSlotButton.target( mt ); bw.knockArrow().cast( h, mt.pos ); waitUntil += 1200; return; }
		if (ws == ++k){ live = 0; log( "BOW 한 발 " + bw.form() + ": 표적 " + mt.HP + "/400" + buffsOf( mt ) ); if (BS[bc] == HeroSubClass.THROWER){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( mt ) ); } return; }
		if (ws == ++k){ if (top() != null) shot( "mark", 1 ); closeAll(); if (++bc < 3){ ws = 3; } return; }
		//진화
		if (ws == ++k){ mt.destroy(); mt.sprite.killAndErase(); setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SPIRIT ); h.lvl = 29; h.STR = 20; h.subClass = HeroSubClass.SNIPER; h.updateHT( true ); log( "BOW 29레벨 " + bstate( h ) + " 진화=" + bw.canEvolve( h ) ); h.earnExp( h.maxExp() - h.exp, getClass() ); log( "BOW " + h.lvl + "레벨 " + bstate( h ) + " 진화=" + bw.canEvolve( h ) ); return; }
		if (ws == ++k){ shot( "evohint", 1 ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "evowin", 1 ); coinFits( "진화할 수 있는 활 창" ); tap( "진화" ); return; }
		if (ws == ++k){ shot( "evoask", 1 ); coinFits( "진화 묻는 창" ); tap( "진화시킨다" ); film( "evolve", 10 ); waitUntil += 1700; return; }
		if (ws == ++k){ live = 0; closeAll(); log( "BOW 진화 → " + bstate( h ) ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "arcwin", 1 ); coinFits( "마법궁 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (ws == ++k){ shot( "bag", 1 ); closeAll(); bc = 0; return; }
		int[][] dirs = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 1, 1 } };
		if (ws == ++k){ log( "BOW 줄 " + Arrays.toString( dirs[bc] ) + " 세움=" + line3( h, dirs[bc] ) ); return; }
		if (ws == ++k){ if (row3 != null){ b0 = hp3(); com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.SpiritArrow ar = bw.knockArrow(); b0 += " · 셋째 겨눔=" + (QuickSlotButton.autoAim( row3[2], ar ) == row3[2].pos) + " 날아갈 칸=셋째 " + (ar.throwPos( h, row3[0].pos ) == row3[2].pos); QuickSlotButton.target( row3[0] ); film( "pierce" + bc, 9 ); ar.cast( h, row3[0].pos ); waitUntil += 1500; } return; }
		if (ws == ++k){ live = 0; if (row3 != null){ Field f = QuickSlotButton.class.getDeclaredField( "lastTarget" ); f.setAccessible( true ); log( "BOW 관통 " + b0 + "  →  " + hp3() + " 계속 겨눔=첫째 " + (f.get( null ) == row3[0]) + " 차례=" + h.ready ); } if (++bc < dirs.length) ws -= 3; else bc = 0; return; }
		//치명타 그림·빈 곳 쏘기
		if (ws == ++k){ line3( h, dirs[0] ); return; }
		if (ws == ++k){ film( "crit", 8 ); com.shatteredpixel.shatteredpixeldungeon.effects.ArcaneBowFX.hit( h.sprite.center(), row3[0].sprite.center(), row3[0].sprite.center(), true ); row3[0].sprite.showStatus( 0xFFD040, "치명타!" ); return; }
		if (ws == ++k){ live = 0; row3[1].HP = 1; row3[2].HP = 1; h.lvl = 30; film( "kill", 8 ); bw.knockArrow().cast( h, row3[1].pos ); waitUntil += 1500; return; }
		if (ws == ++k){ live = 0; log( "BOW 둘째를 겨눠 뒤의 둘 처치: " + hp3() + " 살아 있음 " + row3[1].isAlive() + " " + row3[2].isAlive() + " 차례=" + h.ready ); line3( h, dirs[0] ); return; }
		if (ws == ++k){ for (Mob m : row3){ m.alignment = Char.Alignment.ALLY; } b0 = hp3(); film( "empty", 7 ); int w = Dungeon.level.width(); int up = h.pos; for (int c : PathFinder.NEIGHBOURS8) if (Dungeon.level.passable[h.pos + c] && Actor.findChar( h.pos + c ) == null && c != 1) up = h.pos + c; bw.knockArrow().cast( h, up ); waitUntil += 1200; return; }
		if (ws == ++k){ live = 0; log( "BOW 빈 칸: " + b0 + " → " + hp3() + " 차례=" + h.ready ); for (Mob m : row3) m.alignment = Char.Alignment.ENEMY; row3[1].alignment = Char.Alignment.ALLY; b0 = hp3(); bw.knockArrow().cast( h, row3[0].pos ); waitUntil += 1200; return; }
		if (ws == ++k){ log( "BOW 가운데가 아군이면 건너뜀: " + b0 + " → " + hp3() ); row3[1].alignment = Char.Alignment.ENEMY; bc = 0; return; }
		//저격수의 표식 특수 공격 셋
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon.Augment[] au = com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon.Augment.values();
		if (ws == ++k){ line3( h, dirs[0] ); bw.augment = au[bc]; b0 = hp3(); com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SnipersMark sm = Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SnipersMark.class, 4f ); sm.set( row3[0].id(), 0 ); sm.doAction(); waitUntil += 3000; return; }
		if (ws == ++k){ log( "BOW 저격수 표식 " + bw.augment + ": " + b0 + " → " + hp3() + " 특수 끝남=" + !bw.sniperSpecial + " 차례=" + h.ready ); if (++bc < 3) ws -= 2; else bw.augment = com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon.Augment.NONE; return; }
		if (ws == ++k){ int hp = 0; row3[0].HT = row3[0].HP = 9000000; int dbl = 0; boolean v = row3[0].sprite.visible; row3[0].sprite.visible = false; for (int i = 0; i < 4000; i++) if (bw.proc( h, row3[0], 100 ) == 200) dbl++; row3[0].sprite.visible = v; double av = 0; for (int i = 0; i < 100000; i++) av += bw.damageRoll( h ); setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SPIRIT ); double av0 = 0; for (int i = 0; i < 100000; i++) av0 += bw.damageRoll( h ); String lo = "+" + bw.level(); setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.ARCANE ); h.lvl = 35; lo += " · 35레벨 마법궁 +" + bw.level(); h.lvl = 30; log( "BOW 마법궁 셈: 치명타 " + dbl + "/4000 평균 피해 " + av / 100000 + " (진화 전 " + av0 / 100000 + " " + lo + ")" );
			Bundle b = new Bundle(); b.put( "b", bw ); com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow b2 = (com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow) again( b ).get( "b" ), b3 = (com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow) again( b, "\"form\"", "\"formx\"" ).get( "b" ); log( "BOW 저장: " + b2.form() + " · 예전 저장 " + b3.form() );
			line3( h, dirs[0] ); com.shatteredpixel.shatteredpixeldungeon.items.Item gone = bw.detach( h.belongings.backpack ); Dungeon.level.drop( gone, h.pos + 1 ).sprite.drop(); waitUntil += 900; return; }
		if (ws == ++k){ shot( "floor", 1 ); pickAll( h ); bw = ThrowerBelt.bow(); log( "BOW 바닥에서 주움: " + bstate( h ) ); SPDSettings.language( Languages.ENGLISH ); Messages.setup( Languages.ENGLISH ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "en", 1 ); coinFits( "영어 마법궁" ); closeAll(); setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SPIRIT ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "en", 2 ); coinFits( "영어 활 (변형·진화 둘 다)" ); closeAll(); bw.execute( h, "TRANSFORM" ); return; }
		if (ws == ++k){ shot( "en", 3 ); coinFits( "영어 변형 묻는 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.HUNTRESS, HeroSubClass.SNIPER ) ); return; }
		if (ws == ++k){ shot( "en", 4 ); coinFits( "영어 저격수 설명" ); closeAll(); Messages.setup( Languages.KOREAN ); SPDSettings.language( Languages.KOREAN ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.HUNTRESS, HeroSubClass.SNIPER ) ); return; }
		if (ws == ++k){ shot( "sub", 1 ); coinFits( "저격수 설명" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.HUNTRESS, HeroSubClass.WARDEN ) ); return; }
		if (ws == ++k){ shot( "sub", 2 ); coinFits( "숲지기 설명" ); closeAll(); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (ws == ++k){ h = Dungeon.hero; bw = ThrowerBelt.bow(); setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SPIRIT ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, bw ) ); return; }
		if (ws == ++k){ shot( "land", 1 ); coinFits( "가로 활 창" ); closeAll(); bw.execute( h, "EVOLVE" ); return; }
		if (ws == ++k){ shot( "land", 2 ); coinFits( "가로 진화 묻는 창" ); closeAll(); return; }
		next();
	}

	//마법궁 이펙트: 열두 방향으로 쏘아 화살·꼬리·명중이 한 줄에 놓이는지 느린 화면(0.15배)으로 찍음. 아홉째부터는 비스듬한 방향
	int xs = 0; static final int[][] XD = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 }, { 2, 1 }, { -2, 1 }, { 1, -2 }, { -1, 2 } };
	void bowFxStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; xs++; int k = 0; if (row3 != null) h.HP = h.HT;
		if (xs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (xs == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.lvl = 30; h.STR = 20; h.subClass = HeroSubClass.SNIPER; h.updateHT( true ); h.HP = h.HT; bw = ThrowerBelt.bow(); setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.ARCANE ); bc = 0; return; }
		if (xs == ++k){ if (!line3( h, XD[bc] )) log( "FX 자리 없음 " + Arrays.toString( XD[bc] ) ); waitUntil += 700; return; }
		if (xs == ++k){ if (row3 != null){ slow = 0.15f; b0 = hp3(); film( "d" + (bc < 10 ? "0" : "") + bc, 18 ); bw.knockArrow().cast( h, row3[0].pos ); waitUntil += 5000; } return; }
		if (xs == ++k){ live = 0; slow = 1f; if (row3 != null) log( "FX " + Arrays.toString( XD[bc] ) + " " + b0 + "  →  " + hp3() + " 차례=" + h.ready ); if (++bc < XD.length) xs -= 3; return; }
		//변형한 활 셋: 두 방향씩 (저격은 치명타가 나올 때까지 한 발 더)
		if (xs == ++k){ if (row3 != null) for (Mob m : row3){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } row3 = null; bc = 0; return; }
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form[] fs = { com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SNIPER, com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.WARDEN, com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.THROWER };
		if (xs == ++k){ setForm( fs[bc / 3] ); line3( h, XD[bc % 3 == 0 ? 0 : bc % 3 == 1 ? 5 : 2] ); waitUntil += 700; return; }
		if (xs == ++k){ if (row3 != null){ row3[1].destroy(); row3[1].sprite.killAndErase(); slow = 0.2f; b0 = "" + row3[0].HP; film( "f" + bc, 14 ); bw.knockArrow().cast( h, row3[0].pos ); waitUntil += 4500; } return; }
		if (xs == ++k){ live = 0; slow = 1f; if (row3 != null) log( "FX " + bw.form() + " " + b0 + "  →  " + row3[0].HP + buffsOf( row3[0] ) + " 화살 " + bw.knockArrow().image() + " 차례=" + h.ready ); if (++bc < 9) xs -= 3; else setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.ARCANE ); return; }
		//빈 곳·진화
		if (xs == ++k){ line3( h, XD[0] ); for (Mob m : row3){ m.destroy(); m.sprite.killAndErase(); } slow = 0.15f; film( "empty", 12 ); bw.knockArrow().cast( h, row3[2].pos ); waitUntil += 4000; return; }
		if (xs == ++k){ live = 0; row3 = null; setForm( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SPIRIT ); slow = 0.3f; film( "evolve", 14 ); bw.become( h, com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.ARCANE ); waitUntil += 4000; return; }
		if (xs == ++k){ live = 0; slow = 1f; log( "FX 끝 차례=" + h.ready ); return; }
		next();
	}

	//막대 장인 (12-28): 조립·교체·분해 때 부품과 강화가 그대로인지, 모든 짝이 탈 없이 나가는지, 세기 표, 창, 저장, 실제로 쏘는 그림
	com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit ck;
	int[] tally( Hero h ) throws Exception { //{ 자루, 장식, 마법, 강화 합 }
		int[] t = new int[4]; Class kc = com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.class; Field f = kc.getDeclaredField( "bases" ); f.setAccessible( true ); for (int[] b : (ArrayList<int[]>) f.get( ck )){ t[0]++; t[3] += b[1]; }
		f = kc.getDeclaredField( "ornaments" ); f.setAccessible( true ); for (int n : (int[]) f.get( ck )) t[1] += n; f = kc.getDeclaredField( "magics" ); f.setAccessible( true ); for (int n : (int[]) f.get( ck )) t[2] += n;
		for (Item i : h.belongings){ Wand w = com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.wandOf( i ); if (w == null) continue; WandPart[] p = com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.parts( w ); if (p == null) continue; t[0]++; t[2]++; if (p[1] != null) t[1]++; if (p[2] != null) t[1]++; t[3] += i.trueLevel(); }
		return t; }
	void still(){ for (Actor a : new ArrayList<>( Actor.all() )) if (a instanceof com.shatteredpixel.shatteredpixeldungeon.effects.Pushing) Actor.remove( a ); }
	Mob[] herd; void herd( Hero h, int n ){ int[][] c = { { 3, 0 }, { 4, 0 }, { 3, 1 }, { 4, -1 } }; for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } still(); for (com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob b : Dungeon.level.blobs.values()) b.fullyClear(); h.pos = at( 0, 0 ); h.sprite.place( h.pos ); h.HP = h.HT; for (Buff b : new ArrayList<>( h.buffs() )) if (b instanceof Barrier || b instanceof WandMist || b instanceof com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLivingEarth.RockArmor) b.detach();
		herd = new Mob[n]; for (int i = 0; i < n; i++){ Mob m = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Monk(); m.pos = at( c[i][0], c[i][1] ); m.HT = m.HP = 100000; m.state = m.HUNTING; m.defenseSkill = 0; GameScene.add( m ); try { riSet( m, true ); } catch (Exception e){} herd[i] = m; } Dungeon.observe(); }
	void craftStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; lastReal = System.currentTimeMillis(); xs++; int k = 0; if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 ); WandPart[] V = WandPart.values();
		if (xs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (xs == ++k){ arena( h ); h.lvl = 20; h.updateHT( true ); h.HP = h.HT; WandOfFrost wf = new WandOfFrost(); wf.level( 2 ); wf.collect(); String own = ""; for (Item i : h.belongings) own += " " + i.getClass().getSimpleName(); log( "CRAFT 가진 것:" + own ); if (h.belongings.getItem( MagesStaff.class ) == null){ MagesStaff ms = new MagesStaff( new WandOfMagicMissile() ); ms.identify(); h.belongings.weapon = ms; ms.activate( h ); } com.shatteredpixel.shatteredpixeldungeon.items.TengusMask tm = new com.shatteredpixel.shatteredpixeldungeon.items.TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (xs == ++k){ snap( "mask" ); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.TengusMask.class ).choose( HeroSubClass.WANDWRIGHT ); waitUntil += 1500; return; }
		if (xs == ++k){ ck = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.class ); check( ck != null && h.belongings.getItem( WandOfFrost.class ).isIdentified(), "전직: 세공 도구 " + (ck == null ? null : ck.desc().replace( '\n', ' ' )) ); WandOfFireblast q = new WandOfFireblast(); q.level( 1 ); q.collect(); check( q.isIdentified(), "주운 막대를 바로 감정" );
			show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit( ck ) ); return; }
		if (xs == ++k){ snap( "wnd_new" ); ck.fill(); com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit( ck ); Method um = w.getClass().getDeclaredMethod( "use", Item.class ); um.setAccessible( true ); um.invoke( w, h.belongings.getItem( WandOfFrost.class ) ); show( w ); return; }
		if (xs == ++k){ snap( "wnd_frost" ); LinkedHashMap<Talent, Integer> t3 = h.talents.get( 2 ); t3.put( Talent.LAYERED_ORNAMENT, 3 ); t3.put( Talent.ALTERNATING_CAST, 3 ); t3.put( Talent.PART_SCAVENGER, 3 ); com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit( ck ); Method um = w.getClass().getDeclaredMethod( "use", Item.class ); um.setAccessible( true ); um.invoke( w, h.belongings.getItem( MagesStaff.class ) ); Field sf = w.getClass().getDeclaredField( "slot" ); sf.setAccessible( true ); sf.setInt( w, 2 ); Method bm = w.getClass().getDeclaredMethod( "build" ); bm.setAccessible( true ); bm.invoke( w ); show( w ); return; }
		if (xs == ++k){ snap( "wnd_staff" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( HeroClass.MAGE ) ); return; }
		//부품·강화 보존: 마구 조립·교체·분해
		if (xs == ++k){ closeAll(); int[] a = tally( h ); int bad = 0, done = 0, orig = 0; Random.pushGenerator( 77 ); ArrayList<Item> mine = new ArrayList<>();
			for (int n = 0; n < 3000; n++){ mine.clear(); for (Item i : h.belongings) if (com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.wandOf( i ) != null) mine.add( i ); Item tg = mine.size() > 8 || Random.Int( 3 ) > 0 ? Random.element( mine ) : null;
				if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
				if (tg instanceof Wand && Random.Int( 4 ) == 0){ ck.dismantle( h, (Wand) tg ); h.ready = true; done++; continue; }
				WandPart[] own = tg == null ? new WandPart[4] : com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.parts( com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.wandOf( tg ) ), p = new WandPart[4];
				for (int s = 0; s < 4; s++){ int kind = s == 0 ? 0 : s == 3 ? 2 : 1; ArrayList<WandPart> can = new ArrayList<>(); for (WandPart x : V){ int c = ck.count( kind, x ); if (kind == 1){ if (own[1] == x) c++; if (own[2] == x) c++; if (s == 2 && p[1] == x) c--; } else if (own[s] == x) c++; if (c > 0) can.add( x ); } if (kind == 1) can.add( null ); if (can.isEmpty()) break; p[s] = Random.element( can ); }
				if (p[0] == null || p[3] == null) continue; Item made = ck.craft( h, tg, p[0], p[1], p[2], p[3] ); h.ready = true; done++; Wand mw = com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.wandOf( made ); if (!(mw instanceof CraftedWand)) orig++; if (Random.Int( 25 ) == 0){ made.upgrade(); a[3]++; }
				int[] b = tally( h ); if (!Arrays.equals( a, b ) && bad++ < 5) log( "CRAFT 어긋남 " + n + " " + Arrays.toString( a ) + " → " + Arrays.toString( b ) + " " + made ); }
			h.timeToNow(); Random.popGenerator(); check( bad == 0, "부품·강화 보존: " + done + "번 (원래 막대로 돌아온 것 " + orig + ") 합 " + Arrays.toString( tally( h ) ) + " 어긋남 " + bad ); return; }
		//세기 표: 자루 x 마법, +3, 장식 없음 — 혼자인 적 / 넷
		if (xs == ++k){ Field cu = Item.class.getDeclaredField( "curUser" ); cu.setAccessible( true ); cu.set( null, h ); for (Item i : new ArrayList<>( h.belongings.backpack.items )) if (i instanceof Wand) i.detachAll( h.belongings.backpack );
			for (int n : new int[]{ 1, 4 }) for (WandPart b : V){ String r = ""; for (WandPart m : V){ long sum = 0; int z = 24; for (int i = 0; i < z; i++){ if (i % 6 == 0) herd( h, n ); for (Mob q : herd){ for (Buff bf : new ArrayList<>( q.buffs() )) if (bf.type == Buff.buffType.NEGATIVE) bf.detach(); q.HP = q.HT; } still(); h.HP = h.HT; CraftedWand w = CraftedWand.of( b, null, null, m ); w.level( 3 ); w.curCharges = b == WandPart.FIRE ? 5 : 3; long hp = 0; for (Mob q : herd) hp += q.HP; w.onZap( new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, herd[0].pos, w.collisionProperties( herd[0].pos ) ) ); WandMist mist = h.buff( WandMist.class ); if (mist != null){ for (int t = 0; t < 4 && h.buff( WandMist.class ) != null; t++) mist.act(); if (h.buff( WandMist.class ) != null) h.buff( WandMist.class ).detach(); } for (Mob q : herd) hp -= q.HP; sum += hp; } r += " " + m.name().substring( 0, 3 ) + "=" + Math.round( sum / (float) z ); }
				log( "CRAFT 적" + n + " " + b + ":" + r ); } return; }
		//모든 짝(자루 13 x 마법 13 x 장식 9, 둘째 장식은 돌아가며) 한 번씩: 빈 곳·아군·적
		if (xs == ++k){ int n = 0; for (WandPart b : V) for (WandPart m : V) for (int o = -1; o < 13; o++){ if (o >= 0 && !V[o].hasOrnament()) continue; WandPart o2 = V[(o + 5) % 13].hasOrnament() ? V[(o + 5) % 13] : null; if (n % 40 == 0) herd( h, 4 ); for (Mob q : herd) q.HP = q.HT; CraftedWand w = CraftedWand.of( b, o < 0 ? null : V[o], o2, m ); w.level( n % 11 ); w.curCharges = n % 3; int cell = n % 5 == 0 ? at( 2, -3 ) : herd[n % 4].pos; try { w.onZap( new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, cell, w.collisionProperties( cell ) ) ); if (h.buff( WandMist.class ) != null){ h.buff( WandMist.class ).act(); if (h.buff( WandMist.class ) != null) h.buff( WandMist.class ).detach(); } w.info(); w.name(); w.staffName(); } catch (Throwable e){ check( false, "터짐 " + b + "/" + m + "/" + o + " " + e ); e.printStackTrace(); } still(); h.HP = h.HT; n++; } check( true, "모든 짝 " + n + "가지 쏨" ); herd( h, 0 ); bc = 0; return; }
		//저장
		if (xs == ++k){ CraftedWand w = CraftedWand.of( WandPart.MISSILE, WandPart.EARTH, WandPart.BLAST, WandPart.LIGHTNING ); w.identify(); w.level( 4 ); w.curCharges = 5; Bundle b = new Bundle(); b.put( "w", w ); b.put( "k", ck ); CraftedWand r = (CraftedWand) b.get( "w" ); com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit kr = (com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit) b.get( "k" ); check( r.base == w.base && r.ornament == w.ornament && r.ornament2 == w.ornament2 && r.magic == w.magic && r.level() == 4 && r.curCharges == 5 && r.maxCharges == w.maxCharges && r.image() == w.image(), "저장: " + r.name() + " " + r.status() ); check( kr.total() == ck.total(), "세공 도구 저장 " + kr.total() );
			MagesStaff st = h.belongings.getItem( MagesStaff.class ); ck.fill(); ck.craft( h, st, WandPart.values()[4], null, null, WandPart.values()[2] ); h.ready = true; b = new Bundle(); b.put( "s", st ); MagesStaff sr = (MagesStaff) b.get( "s" ); check( sr.name().equals( st.name() ) && sr.status().equals( st.status() ), "지팡이 저장: " + sr.name() + " " + sr.status() ); CraftedWand up = CraftedWand.of( WandPart.FIRE, null, null, WandPart.LIGHTNING ); up.identify(); up.collect(); info( up ); return; }
		if (xs == ++k){ snap( "info" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUpgrade( new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade(), h.belongings.getItem( MagesStaff.class ), false ) ); return; }
		if (xs == ++k){ snap( "upgrade" ); info( h.belongings.getItem( MagesStaff.class ) ); return; }
		if (xs == ++k){ snap( "staff" ); for (Item i : new ArrayList<>( h.belongings.backpack.items )) if (i instanceof Wand) i.detachAll( h.belongings.backpack ); for (int i = 0; i < 12; i++){ CraftedWand w = CraftedWand.of( V[(i * 5) % 13], i % 4 == 0 ? null : V[new int[]{ 0, 1, 3, 7, 8, 9, 11, 12 }[i % 8]], null, V[(i * 3 + 1) % 13] ); w.identify(); w.collect(); } show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (xs == ++k){ snap( "bag" ); for (Item i : new ArrayList<>( h.belongings.backpack.items )) if (i instanceof Wand) i.detachAll( h.belongings.backpack ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (xs == ++k){ com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit( ck ); Method um = w.getClass().getDeclaredMethod( "use", Item.class ); um.setAccessible( true ); um.invoke( w, h.belongings.getItem( MagesStaff.class ) ); show( w ); return; }
		if (xs == ++k){ snap( "land" ); Gdx.graphics.setWindowedMode( 1500, 1100 ); waitUntil += 4000; bc = 0; return; }
		//실제로 쏘기: 자루마다 다른 마법으로
		if (xs == ++k){ com.watabou.noosa.Camera.main.zoom( 6 ); herd( h, 4 ); com.watabou.noosa.Camera.main.snapTo( at( 2, 0 ) % Dungeon.level.width() * 16 + 8, at( 2, 0 ) / Dungeon.level.width() * 16 + 8 ); CraftedWand w = CraftedWand.of( V[bc], bc % 2 == 0 ? WandPart.LIGHTNING : null, null, V[new int[]{ 9, 3, 1, 2, 3, 1, 7, 12, 5, 0, 4, 10, 11 }[bc]] ); w.level( 3 ); w.identify(); w.curCharges = bc == 12 ? 0 : w.maxCharges; w.collect(); rw = w; b0 = w.name() + " " + w.status() + " 체력 " + h.HP; slow = 0.35f; film( "z" + (bc < 10 ? "0" : "") + bc, 10 ); w.execute( h, "ZAP" ); GameScene.handleCell( herd[0].pos ); waitUntil += 3500; return; }
		if (xs == ++k){ live = 0; slow = 1f; String r = ""; for (Mob m : herd) r += " " + (100000 - m.HP) + buffsOf( m ); log( "CRAFT 쏨 " + b0 + " →" + r + " | 충전 " + rw.status() + " 영웅 " + h.HP + "+" + h.shielding() + " 차례=" + h.ready ); rw.detachAll( h.belongings.backpack ); if (++bc < 13) xs -= 2; return; }
		log( "CRAFT 문제 " + pBad ); next();
	}

	//검투사 연계 기술의 이펙트와 광전사의 받는 피해 감소 (12-28)
	void gladStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 700; xs++; int k = 0; h.HP = h.HT; Combo.ComboMove[] mv = Combo.ComboMove.values();
		if (xs == ++k){ Gdx.graphics.setWindowedMode( 1500, 1100 ); waitUntil += 4000; return; }
		if (xs == ++k){ h.STR = 20; h.lvl = 20; h.updateHT( true ); arena( h ); com.watabou.noosa.Camera.main.zoom( 7 ); wield( h, Longsword.class, 2 ); h.subClass = HeroSubClass.GLADIATOR; bc = 0; return; }
		if (xs == ++k){ foes( h, 1, false, 5000 ); if (bc % 2 == 1){ am[0].pos = at( -1, 1 ); am[0].sprite.place( am[0].pos ); } if (h.buff( Combo.class ) != null) h.buff( Combo.class ).detach(); Combo c = Buff.affect( h, Combo.class ); Field cf = Combo.class.getDeclaredField( "count" ); cf.setAccessible( true ); cf.setInt( c, 12 ); return; }
		if (xs == ++k){ Combo c = h.buff( Combo.class ); slow = 0.3f; film( "g" + bc, bc / 2 == 4 ? 40 : 26 ); c.useMove( mv[bc / 2] ); if (mv[bc / 2] != Combo.ComboMove.PARRY) GameScene.handleCell( am[0].pos ); else am[0].attack( h ); waitUntil += 5000; return; }
		if (xs == ++k){ live = 0; slow = 1f; log( "GLAD " + mv[bc / 2] + " " + bc + " 체력 " + am[0].HP + " 차례=" + h.ready ); if (++bc < 10) xs -= 3; return; }
		if (xs == ++k){ h.subClass = HeroSubClass.BERSERKER; if (h.buff( Combo.class ) != null) h.buff( Combo.class ).detach(); Berserk b = Buff.affect( h, Berserk.class ); Field pf = Berserk.class.getDeclaredField( "power" ); pf.setAccessible( true );
			for (float p : new float[]{ 0f, 0.4f, 1f, 1.5f }){ pf.setFloat( b, p ); int[] in = { 1, 7, 40 }; String r = ""; for (int d : in){ long sum = 0; for (int i = 0; i < 20000; i++) sum += Berserk.reduceDamage( h, d, am[0] ); r += " " + d + "→" + sum / 20000f; } log( "GLAD 분노 " + p + ":" + r + " | " + b.desc().replace( '\n', ' ' ).substring( Math.max( 0, b.desc().length() - 90 ) ) ); }
			pf.setFloat( b, 0.6f ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( b ) ); return; }
		if (xs == ++k){ shot( "rage", 1 ); closeAll(); return; }
		next();
	}

	//변형한 활 셋의 이펙트 (12-28): 활마다 네 방향, 저격은 치명타도. 멀리·가까이, 빈 곳, 연달아 쏘기
	static final int[][] B3 = { { -4, 0, 8, 0 }, { -3, -3, 5, 4 }, { 0, -4, 0, 7 }, { 4, 3, -7, -4 }, { -1, 0, 1, 0 } };
	void bow3Step( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 700; xs++; int k = 0; h.HP = h.HT;
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form[] fs = { com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SNIPER, com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.SNIPER, com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.WARDEN, com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.THROWER };
		int f = bc / 5, d = bc % 5;
		if (xs == ++k){ Gdx.graphics.setWindowedMode( 1500, 1100 ); waitUntil += 4000; return; }
		if (xs == ++k){ h.STR = 20; arena( h ); com.watabou.noosa.Camera.main.zoom( 6 ); bw = ThrowerBelt.bow(); bc = 0; return; }
		if (xs == ++k){ setForm( fs[f] ); h.lvl = f == 1 ? 100 : 1; h.updateHT( true ); com.shatteredpixel.shatteredpixeldungeon.effects.BowFX.preload( fs[f] ); foes( h, 1, false, 100000 ); h.pos = at( B3[d][0], B3[d][1] ); h.sprite.place( h.pos ); am[0].pos = at( B3[d][0] + B3[d][2], B3[d][1] + B3[d][3] ); am[0].sprite.place( am[0].pos ); Dungeon.observe(); GameScene.updateFog(); return; }
		if (xs == ++k){ slow = 0.12f; film( "b" + f + d, 16 ); bw.knockArrow().cast( h, am[0].pos ); waitUntil += 5500; return; }
		if (xs == ++k){ live = 0; slow = 1f; log( "BOW3 " + bw.form() + (f == 1 ? "(치명타)" : "") + " " + d + " 체력 " + am[0].HP + buffsOf( am[0] ) + " 차례=" + h.ready ); if (++bc < 20) xs -= 3; else { bc = 10; h.lvl = 1; } return; }
		//빈 곳과 연달아 쏘기: 남은 이펙트가 없는지
		if (xs == ++k){ setForm( fs[bc / 5] ); foes( h, 1, false, 100000 ); slow = 0.15f; film( "e" + bc / 5, 8 ); bw.knockArrow().cast( h, at( 4, 3 ) ); waitUntil += 3500; return; }
		if (xs == ++k){ live = 0; slow = 1f; am[0].pos = at( 3, 0 ); am[0].sprite.place( am[0].pos ); for (int i = 0; i < 3; i++) ((com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite) h.sprite.parent.recycle( com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite.class )).reset( h.sprite.center(), am[0].sprite.center(), bw.knockArrow(), null ); film( "r" + bc / 5, 4 ); waitUntil += 1500; return; }
		if (xs == ++k){ live = 0; int left = 0; Field ef = GameScene.class.getDeclaredField( "effects" ); ef.setAccessible( true ); Field sf = GameScene.class.getDeclaredField( "scene" ); sf.setAccessible( true ); Field mf = Group.class.getDeclaredField( "members" ); mf.setAccessible( true ); for (Object o : (ArrayList) mf.get( ef.get( sf.get( null ) ) )) if (o != null && ((Gizmo) o).exists && o.getClass().getName().contains( "BowFX" )) left++; log( "BOW3 연달아 " + bw.form() + " 남은 이펙트 " + left ); bc += 5; if (bc < 20) xs -= 3; else bc = 0; return; }
		//굴절광과 프리즘의 굵기, 더 걸 것이 없는 적에게 쏜 나락의 막대
		if (xs == ++k){ h.lvl = 20; h.updateHT( true ); foes( h, 5, true, 3000 ); rw = (Wand) mk( bc == 0 ? WandOfPrismaticLight.class : WandOfPrism.class, 3 ); rw.collect(); slow = 0.25f; film( "ray" + bc, 7 ); rw.execute( h, "ZAP" ); GameScene.handleCell( am[0].pos ); waitUntil += 2800; return; }
		if (xs == ++k){ live = 0; slow = 1f; rw.detachAll( h.belongings.backpack ); if (++bc < 2) xs -= 2; return; }
		if (xs == ++k){ foes( h, 2, false, 3000 ); rw = (Wand) mk( WandOfAbyss.class, 2 ); rw.collect(); Field cu = Item.class.getDeclaredField( "curUser" ); cu.setAccessible( true ); cu.set( null, h ); Buff.affect( am[0], Doom.class ); am[0].HP = am[0].HT = 5000;
			for (int i = 0; i < 16; i++){ rw.onZap( new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, am[0].pos, com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica.STOP_TARGET ) ); String r = ""; for (Buff b : am[0].buffs()) if (b instanceof FlavourBuff) r += " " + b.getClass().getSimpleName() + "=" + Math.round( b.cooldown() ); log( "BOW3 나락 " + i + r ); } shot( "prolong", 1 ); return; }
		next();
	}

	//개발자 상자의 '영혼의 활' 분류: 다섯 가지를 눌러 받고(전사로도) 쏘아 봄, 다른 분류가 그대로인지
	int vs = 0; static final String[] BN = { "영혼의 활", "저격의 활", "생명의 활", "표적의 활", "영혼의 마법궁" };
	void devBowStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; vs++; int k = 0;
		if (vs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (vs == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.STR = 18; log( "DEV 영웅 " + h.heroClass ); chestAt( "MISC_EQUIPMENT" ); return; }
		if (vs == ++k){ return; }
		if (vs == ++k){ shot( "bows", 1 ); coinFits( "기타 장비 분류" ); bc = 0; return; }
		if (vs == ++k){ Window w = top(); com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock b = null; Field f = w.getClass().getDeclaredField( "cells" ); f.setAccessible( true ); for (Object o : (ArrayList) f.get( w )) if ((b = text( (Group) o, BN[bc] )) != null) break; if (b == null) log( "DEV 단추 없음 " + BN[bc] ); else tapAt( b.left() + b.width() / 2f, b.top() + b.height() / 2f ); if (++bc < BN.length) vs--; return; }
		if (vs == ++k){ shot( "bows", 2 ); closeAll(); String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow) r += " [" + i.title() + " " + ((com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow) i).form() + " " + i.actions( h ) + "]"; log( "DEV 받은 활" + r ); chestAt( "MISC_EQUIPMENT" ); return; }
		if (vs == ++k){ shot( "misc", 1 ); closeAll(); for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow && ((com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow) i).form() == com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.Form.ARCANE) bw = (com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow) i; line3( h, XD[0] ); return; }
		if (vs == ++k){ b0 = hp3(); bw.setCurrent( h ); bw.knockArrow().cast( h, row3[0].pos ); waitUntil += 1500; return; }
		if (vs == ++k){ log( "DEV 마법궁 쏘기 " + b0 + " → " + hp3() + " 차례=" + h.ready ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (vs == ++k){ shot( "bag", 1 ); chestAt( "ARMOR" ); tap( "방어구" ); return; }
		if (vs == ++k){ shot( "cats", 1 ); closeAll(); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (vs == ++k){ chestAt( "MISC_EQUIPMENT" ); return; }
		if (vs == ++k){ shot( "land", 1 ); coinFits( "가로 기타 장비 분류" ); closeAll(); return; }
		next();
	}

	//동양풍 무기와 합성 장비: 무기마다 평타 셈(고유 효과) → 결투가 능력 → 이펙트 → 지팡이 숨결 → 기본 영혼의 활 이펙트 → 창
	int as = 0, ai = 0; Mob[] am; MeleeWeapon aw; String a0;
	static final Class[] AW = { BambooSword.class, IronFan.class, Hwando.class, WindFireWheels.class, ChainSickle.class, CrescentBlade.class, HorseCleaver.class, SkyHalberd.class, AncientRuneSword.class, HauntedKatana.class, DragonSlayer.class, GreatDragonBlade.class };
	static final int[] AD = { 2, 1, 2, 1, 4, 1, 1, 2, 1, 2, 1, 1 };
	void arena( Hero h ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		int w = Dungeon.level.width(), ht = Dungeon.level.height(); ox = Math.max( 7, Math.min( w - 8, h.pos % w ) ); oy = Math.max( 6, Math.min( ht - 7, h.pos / w ) );
		for (int x = -6; x <= 6; x++) for (int y = -5; y <= 5; y++){ Level.set( at( x, y ), Math.abs( x ) == 6 || Math.abs( y ) == 5 ? Terrain.WALL : Terrain.EMPTY ); com.shatteredpixel.shatteredpixeldungeon.items.Heap q = Dungeon.level.heaps.get( at( x, y ) ); if (q != null) q.destroy(); }
		Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); com.watabou.noosa.Camera.main.zoom( 6 );
	}
	void foes( Hero h, int dist, boolean three, int hp ){
		if (am != null) for (Mob m : am){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		for (com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob b : Dungeon.level.blobs.values()) b.fullyClear();
		h.pos = at( -2, 0 ); h.sprite.place( h.pos ); h.sprite.idle(); int[][] c = three ? new int[][]{ { dist, 0 }, { dist, -1 }, { dist, 1 } } : new int[][]{ { dist, 0 } }; am = new Mob[c.length];
		for (int i = 0; i < c.length; i++){ Mob m = new Rat(); m.pos = at( -2 + c[i][0], c[i][1] ); m.HT = m.HP = hp; m.state = m.PASSIVE; m.defenseSkill = 0; GameScene.add( m ); am[i] = m; }
		Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( at( 0, 0 ) % Dungeon.level.width() * 16 + 8, at( 0, 0 ) / Dungeon.level.width() * 16 + 8 );
	}
	String astate( Hero h ){ String r = "영웅 " + (h.pos % Dungeon.level.width() - ox) + "," + (h.pos / Dungeon.level.width() - oy) + " 보호막 " + h.shielding(); for (Mob m : am) r += " | " + (m.isAlive() ? m.HP + "@" + (m.pos % Dungeon.level.width() - ox) + "," + (m.pos / Dungeon.level.width() - oy) + buffsOf( m ) : "죽음"); return r; }
	void wield( Hero h, Class c, int lvl ){ aw = (MeleeWeapon) Reflection.newInstance( c ); aw.level( lvl ); aw.identify(); h.belongings.weapon = aw; h.STR = aw.STRReq(); aw.activate( h ); }
	void useAbility( Hero h, int target ) throws Exception { Method m = null; Class c = aw.getClass(); while (m == null){ try { m = c.getDeclaredMethod( "duelistAbility", Hero.class, Integer.class ); } catch (NoSuchMethodException e){ c = c.getSuperclass(); } } m.setAccessible( true ); m.invoke( aw, h, (Integer) target ); }
	void armsStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; as++; int k = 0;
		if (as == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (as == ++k){ h.lvl = 20; h.updateHT( true ); arena( h ); log( "ARMS 영웅 " + h.heroClass ); return; }
		if (as == ++k){
			for (int i = 0; i < AW.length; i++) for (int d = 1; d <= 2; d++){
				wield( h, AW[i], 0 ); if (d == 2 && aw.RCH < 2) continue;
				foes( h, d, true, 1000000 ); for (Mob m : am) m.sprite.visible = false; int n = 600, bleed = 0, hex = 0, burn = 0, sh = 0; double exp = 0; for (int q = 0; q < 20000; q++) exp += aw.damageRoll( h );
				for (int q = 0; q < n; q++){ h.belongings.weapon = aw; if (AW[i] == Hwando.class && q % 3 == 0 && h.buff( Hwando.Drawn.class ) != null) h.buff( Hwando.Drawn.class ).detach(); h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY );
					if (am[0].buff( Bleeding.class ) != null){ bleed++; am[0].buff( Bleeding.class ).detach(); } if (am[0].buff( Hex.class ) != null){ hex++; am[0].buff( Hex.class ).detach(); } if (am[0].buff( Burning.class ) != null){ burn++; for (Mob m : am) if (m.buff( Burning.class ) != null) m.buff( Burning.class ).detach(); } if (h.shielding() > 0){ sh++; h.buff( Barrier.class ).detach(); } }
				log( "ARMS 셈 " + aw.name() + " " + aw.tier + "티어 거리" + d + " 피해 " + aw.min() + "~" + aw.max() + " 막기 " + aw.defenseFactor( h ) + " 힘 " + aw.STRReq() + ": 굴림 평균 " + Math.round( exp / 200 ) / 100f + " → 맞은 평균 " + (1000000 - am[0].HP) / (float) n + " 옆 " + (1000000 - am[1].HP) / (float) n + "," + (1000000 - am[2].HP) / (float) n + " 출혈 " + bleed + " 주술 " + hex + " 화상 " + burn + " 보호막 " + sh + " (/600)" );
				int s10 = aw.max( 10 ); System.out.println( "   +10 " + aw.min( 10 ) + "~" + s10 + " · " + aw.info().replace( '\n', ' ' ) );
			}
			DragonSlayer ds = new DragonSlayer(); Mob q1 = new DragonNestMobs.Whelp(), q2 = new DM300(), q3 = new Rat(); String r = ""; for (Mob q : new Mob[]{ q1, q2, q3 }) r += " " + q.name() + "=" + ds.proc( h, q, 100 ); log( "ARMS 용살검 100 →" + r );
			return; }
		if (as == ++k){ foes( h, AD[ai], AD[ai] == 1, 500 ); wield( h, AW[ai], 2 ); Buff.affect( h, MeleeWeapon.Charger.class ).charges = 6; if (AW[ai] == WindFireWheels.class) for (int q = 0; q < 3; q++) Buff.affect( h, Sai.ComboStrikeTracker.class ).addHit( am[0] ); a0 = astate( h ); film( "ab" + (ai < 10 ? "0" : "") + ai, 7 ); if (aw.targetingPrompt() == null) aw.execute( h, "ABILITY" ); else useAbility( h, am[0].pos ); waitUntil += 1500; return; }
		if (as == ++k){ live = 0; log( "ARMS 능력 " + aw.name() + " '" + Messages.get( aw, "ability_name" ) + "' 고르기=" + aw.targetingPrompt() + ": " + a0 + "  →  " + astate( h ) + " 충전 " + h.buff( MeleeWeapon.Charger.class ).charges + " 차례=" + h.ready + " 강화 창 " + aw.upgradeAbilityStat( 3 ) ); if (++ai < AW.length) as -= 2; else ai = 0; return; }
		//고유 효과가 터진 평타 그림
		if (as == ++k){ wield( h, AW[ai], 0 ); foes( h, Math.min( 2, aw.RCH ), aw.RCH == 1, 3000 ); if (h.buff( Hwando.Drawn.class ) != null) h.buff( Hwando.Drawn.class ).detach(); for (int q = 0; q < 2; q++) aw.proc( h, am[0], 1 ); if (AW[ai] == AncientRuneSword.class) aw.proc( h, am[0], 1 ); if (AW[ai] == GreatDragonBlade.class || AW[ai] == Hwando.class) { wield( h, AW[ai], 0 ); if (AW[ai] == GreatDragonBlade.class){ aw.proc( h, am[0], 0 ); aw.proc( h, am[0], 0 ); } if (h.buff( Hwando.Drawn.class ) != null) h.buff( Hwando.Drawn.class ).detach(); }
			Random.pushGenerator( AW[ai] == HauntedKatana.class || AW[ai] == IronFan.class || AW[ai] == WindFireWheels.class ? 4 : 1 ); film( "hit" + (ai < 10 ? "0" : "") + ai, 6 ); if (AW[ai] == DragonSlayer.class) Buff.affect( am[0], ChampionEnemy.Blessed.class ); waitUntil += 1500; am[0].sprite.visible = true; for (Mob m : am) m.defenseSkill = 0; a0 = astate( h ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); h.interrupt(); GameScene.handleCell( am[0].pos ); return; }
		if (as == ++k){ live = 0; try { Random.popGenerator(); } catch (Exception e){ } log( "ARMS 평타 " + aw.name() + ": " + a0 + " → " + astate( h ) ); if (++ai < AW.length) as -= 2; else ai = 0; return; }
		//석상이 들었을 때 (영웅이 맞는 쪽)
		if (as == ++k){ for (int i = 0; i < 8; i++){ foes( h, 2, false, 500 ); int hp = h.HP; Statue st = new Statue(){ { } }; Field wf = Statue.class.getDeclaredField( "weapon" ); wf.setAccessible( true ); wf.set( st, Reflection.newInstance( AW[i] ) ); st.pos = at( -1, 0 ); st.HT = st.HP = 500; st.state = st.PASSIVE; GameScene.add( st ); for (int q = 0; q < 12; q++){ h.HP = h.HT; st.attack( h, 1, 0, Char.INFINITE_ACCURACY ); } log( "ARMS 석상 " + ((com.shatteredpixel.shatteredpixeldungeon.items.Item) wf.get( st )).name() + ": 영웅 " + h.HP + "/" + h.HT + buffsOf( h ) ); h.HP = h.HT; for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Bleeding) b.detach(); st.destroy(); st.sprite.killAndErase(); } return; }
		//용 숨결의 지팡이
		com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff ds = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff.class );
		if (as == ++k){ ds = new com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff(); ds.level( 4 ); ds.identify(); ds.curCharges = ds.maxCharges; ds.collect(); foes( h, 4, true, 500 ); com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast fb = new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast(); fb.level( 4 ); fb.curCharges = ds.curCharges; log( "ARMS 지팡이 " + ds.title() + " " + ds.status() + " 피해 " + ds.min() + "~" + ds.max() + " (화염 폭발 " + fb.min() + "~" + fb.max() + ") " + ds.upgradeStat1( 4 ) + " " + ds.upgradeStat2( 4 ) + " " + ds.upgradeStat3( 4 ) ); film( "breath", 10 ); ds.execute( h, "ZAP" ); GameScene.handleCell( am[0].pos ); waitUntil += 1800; return; }
		if (as == ++k){ live = 0; int fire = 0; com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob b = Dungeon.level.blobs.get( com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ); if (b != null && b.cur != null) for (int c : b.cur) if (c > 0) fire++; log( "ARMS 숨결 → " + astate( h ) + " 불 " + fire + "칸 충전 " + ds.status() ); ds.detachAll( h.belongings.backpack ); if (b != null) b.fullyClear(); for (Buff q : h.buffs().toArray( new Buff[0] )) if (q instanceof Burning) q.detach(); return; }
		//기본 영혼의 활
		if (as == ++k){ bw = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow(); bw.identify(); foes( h, 4, false, 500 ); if (ai == 1){ am[0].pos = at( 1, 3 ); am[0].sprite.place( am[0].pos ); } bw.setCurrent( h ); film( "bow" + ai, 9 ); bw.knockArrow().cast( h, am[0].pos ); waitUntil += 900; return; }
		if (as == ++k){ live = 0; log( "ARMS 영혼의 활: " + astate( h ) ); if (++ai < 2) as -= 2; else ai = 0; return; }
		//에테르 점토로 빚은 모양
		if (as == ++k){ foes( h, 1, true, 100000 ); String r = ""; for (int i = 0; i < 8; i++){ EtherClay cl = new EtherClay(); cl.shape( AW[i] ); r += " " + EtherClay.formImage( (MeleeWeapon) Reflection.newInstance( AW[i] ) ) + ":" + cl.proc( h, am[0], 100 ); if (i == 5) GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, cl ) ); } log( "ARMS 점토" + r ); return; }
		if (as == ++k){ shot( "clay", 1 ); closeAll(); com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn dh = new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn(); for (Class c : AW){ MeleeWeapon m = (MeleeWeapon) Reflection.newInstance( c ); m.identify(); m.collect( h.belongings.backpack ); } dh.collect(); new com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff().identify().collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (as == ++k){ shot( "bag", 1 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( GreatDragonBlade.class ) ) ); return; }
		if (as == ++k){ shot( "wnd", 1 ); coinFits( "고룡대도" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( AncientRuneSword.class ) ) ); return; }
		if (as == ++k){ shot( "wnd", 2 ); coinFits( "고대 룬 대검" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn.class ) ) ); return; }
		if (as == ++k){ shot( "wnd", 3 ); coinFits( "용의 뿔" ); closeAll(); chestAt( "MELEE_WEAPONS" ); return; }
		if (as == ++k){ for (int i = 0; i < 9; i++) if (text( top(), "고룡대도" ) == null) tap( "다음 >" ); return; }
		if (as == ++k){ shot( "chest", 1 ); coinFits( "근접 무기 분류" ); chestAt( "MISC_EQUIPMENT" ); return; }
		if (as == ++k){ shot( "chest", 2 ); coinFits( "기타 장비 분류" ); closeAll(); Messages.setup( Languages.ENGLISH ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( ChainSickle.class ) ) ); return; }
		if (as == ++k){ shot( "en", 1 ); coinFits( "영어 사슬낫" ); closeAll(); Messages.setup( Languages.KOREAN ); return; }
		next();
	}

	//합성: 솥에서 조합 다섯 (금화가 모자랄 때·장착한 무기·저주받은 무기), 안내서 '합성' 쪽, 이어받는 것, 저장, 붉은 고룡의 뿔
	int ys = 0, yp = 0, yc = 0; boolean yLand;
	com.shatteredpixel.shatteredpixeldungeon.items.Item[][] yr;
	AlchemyScene pot(){ return (AlchemyScene) Game.scene(); }
	Object pf( String n ) throws Exception { Field f = AlchemyScene.class.getDeclaredField( n ); f.setAccessible( true ); return f.get( Game.scene() ); }
	Object cf( Object o, String n ) throws Exception { Field f = o.getClass().getDeclaredField( n ); f.setAccessible( true ); return f.get( o ); }
	void synthStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; ys++; int k = 0;
		if (ys == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (ys == ++k){ arena( h ); foes( h, 4, false, 50 ); am[0].destroy(); am[0].sprite.killAndErase(); for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings.backpack.items.toArray( new com.shatteredpixel.shatteredpixeldungeon.items.Item[0] )) if (!(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag)) i.detachAll( h.belongings.backpack );
			RunicBlade rb = new RunicBlade(); rb.level( 3 ); rb.enchant( new com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blazing() ); rb.augment = com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon.Augment.SPEED; Katana ka = new Katana(); ka.level( 2 ); ka.masteryPotionBonus = true; Longsword ls = new Longsword(); ls.level( 1 ); Greatsword gs = new Greatsword(); gs.level( 4 ); gs.enchantHardened = true; gs.enchant(); com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast fb = new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast(); fb.level( 2 ); fb.resinBonus = 1; fb.updateLevel();
			for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : new com.shatteredpixel.shatteredpixeldungeon.items.Item[]{ rb, ka, ls, gs, fb }) i.identify(); fb.curCharges = 3;
			yr = new com.shatteredpixel.shatteredpixeldungeon.items.Item[][]{ { rb, new com.shatteredpixel.shatteredpixeldungeon.items.quest.GolemHeart() }, { ka, new com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard() }, { ls, new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn() }, { gs, new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn() }, { fb, new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn() } };
			for (com.shatteredpixel.shatteredpixeldungeon.items.Item[] r : yr) for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : r) i.collect(); Dungeon.gold = 300; Dungeon.energy = 45; h.belongings.weapon = new Longsword(); h.belongings.weapon.identify();
			String u = ""; Katana bad = new Katana(); bad.cursed = bad.cursedKnown = true; Katana un = new Katana(); for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : new com.shatteredpixel.shatteredpixeldungeon.items.Item[]{ rb, h.belongings.weapon, bad, un, new Sword(), fb, yr[2][1] }) u += " " + i.name() + "=" + com.shatteredpixel.shatteredpixeldungeon.items.Recipe.usableInRecipe( i ); log( "SYN 솥에 넣기:" + u );
			Game.switchScene( AlchemyScene.class ); return; }
		if (ys == 3){ return; }
		k = 3;
		if (ys == ++k){ //붉은 고룡의 뿔
			Dungeon.level.locked = false; RedDragon d = new RedDragon(); d.pos = at( 2, -1 ); d.state = d.PASSIVE; GameScene.add( d ); waitUntil += 800; am = new Mob[]{ d }; return; }
		if (ys == ++k){ film( "horn", 10 ); try { am[0].die( null ); } catch (Throwable e){ log( "SYN 고룡 죽음 " + e ); e.printStackTrace( System.out ); } waitUntil += 1500; return; }
		if (ys == ++k){ live = 0; String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : q.items) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn || i instanceof com.shatteredpixel.shatteredpixeldungeon.items.Amulet) r += " " + i.name() + "@" + (q.pos % Dungeon.level.width() - ox) + "," + (q.pos / Dungeon.level.width() - oy) + " x" + i.quantity(); log( "SYN 고룡이 남긴 것:" + r + " 있던 자리 " + (am[0].pos % Dungeon.level.width() - ox) + "," + (am[0].pos / Dungeon.level.width() - oy) ); shot( "horn", 11 ); return; }
		finishAll();
	}
	String made( com.shatteredpixel.shatteredpixeldungeon.items.Item i ){ String r = i.title() + " +" + i.trueLevel() + " 감정 " + i.isIdentified() + " 그림 " + i.image(); if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon){ com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon w = (com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon) i; r += " 부여 " + (w.enchantment == null ? "-" : w.enchantment.name()) + " 증강 " + w.augment + " 숙련 " + w.masteryPotionBonus + " 굳힘 " + w.enchantHardened; } else if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand){ com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand w = (com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand) i; r += " 충전 " + w.status() + " 수지 " + w.resinBonus + " 레벨 " + w.level(); } return r; }
	boolean labs; MagesStaff stf;
	HashSet<Class> madeSeen = new HashSet<>();
	void potStep() throws Exception {
		if (list.get( idx ).kind.equals( "wands" )){ tier4Step(); return; }
		if (labs){ String r = ""; Dungeon.challenges = 0; for (int n = 0; n < 8; n++) for (int d = 26; d <= 29; d++){ if (d == 26) Dungeon.LimitedDrops.LAB_ROOM.count = 5; Dungeon.depth = d; Level l = Dungeon.newLevel(); int pots = 0; for (int t : l.map) if (t == Terrain.ALCHEMY) pots++; r += (d == 26 ? " |" : "") + " " + d + "층:" + pots; } log( "REL 연금술 솥" + r ); finishAll(); return; }
		waitUntil = System.currentTimeMillis() + 900; yp++; int k = 0; Hero h = Dungeon.hero; Object[] comb = (Object[]) pf( "combines" );
		if (yp == ++k){ waitUntil += 900; return; }
		if (yp == ++k){ ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> in = fresh( yr[0] ); pot().populate( in, h.belongings ); return; }
		if (yp == ++k){ shot( yLand ? "land" : "poor", 1 ); log( "POT 금화 300: 단추 " + ((com.watabou.noosa.Gizmo) comb[0]).active + " 글 " + ((com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock) cf( comb[0], "goldText" )).text().replace( '\n', ' ' ) ); if (yLand){ Game.switchScene( GameScene.class ); return; } pot().clearSlots(); Dungeon.gold = 2600; Dungeon.energy = 45; return; }
		boolean rel = list.get( idx ).kind.equals( "relic" ); if (rel && Dungeon.gold < 2600) Dungeon.gold = 2600;
		if (yp == ++k){ if (rel && yc > 0) for (Item i : yr[yc]) i.collect(); ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> in = fresh( yr[yc] ); pot().populate( in, h.belongings ); return; }
		if (yp == ++k){ shot( "ready", 5 ); Object[] ins = (Object[]) pf( "inputs" ); String r = ""; for (Object o : ins){ com.shatteredpixel.shatteredpixeldungeon.items.Item i = (com.shatteredpixel.shatteredpixeldungeon.items.Item) cf( o, "item" ); if (i != null) r += " [" + i.title() + (i.isEquipped( h ) ? " 장착!" : "") + "]"; } boolean on = ((com.watabou.noosa.Gizmo) comb[0]).active; log( "POT 재료" + r + " 단추 " + on + " 금화 " + Dungeon.gold + " 에너지 " + Dungeon.energy ); if (on) call( pot(), AlchemyScene.class, "combine", new Class[]{ int.class }, 0 ); return; }
		if (yp == ++k){ shot( "made", 5 ); String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings) if (com.shatteredpixel.shatteredpixeldungeon.items.Synthesis.isMade( i ) && (!rel || i.getClass() == Reflection.newInstance( i.getClass() ).getClass() && !madeSeen.contains( i.getClass() ))){ madeSeen.add( i.getClass() ); r = made( i ) + (i instanceof Armor ? " 문양 " + ((Armor) i).glyph + " 인장 " + (((Armor) i).checkSeal() != null) : ""); } log( "POT 합성 → " + r + " · 금화 " + Dungeon.gold + " 에너지 " + Dungeon.energy ); Dungeon.energy = 45; if (++yc < yr.length) yp -= 3; return; }
		if (yp == ++k){ pot().clearSlots(); String r = ""; Bundle b = new Bundle(); int n = 0; ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> all = new ArrayList<>(); for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings) if (com.shatteredpixel.shatteredpixeldungeon.items.Synthesis.isMade( i )) all.add( i ); for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : all) b.put( "i" + n++, i ); Bundle c = again( b ); for (int i = 0; i < n; i++) log( "POT 저장 " + made( (com.shatteredpixel.shatteredpixeldungeon.items.Item) c.get( "i" + i ) ) );
			String left = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : h.belongings) left += " " + i.name() + (i.isEquipped( h ) ? "(장착)" : ""); log( "POT 남은 가방:" + left );
			//장착한 장검은 빠른 투입으로도 들어가지 않아야 함
			new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn().collect(); Longsword ls = new Longsword(); ls.identify(); ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> in = new ArrayList<>(); in.add( ls ); in.add( new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn() ); pot().populate( in, h.belongings ); String r2 = ""; for (Object o : (Object[]) pf( "inputs" )){ com.shatteredpixel.shatteredpixeldungeon.items.Item i = (com.shatteredpixel.shatteredpixeldungeon.items.Item) cf( o, "item" ); if (i != null) r2 += " " + i.name(); } log( "POT 장착한 장검 빠른 투입 → 솥:" + r2 + " · 장착 그대로=" + (h.belongings.weapon instanceof Longsword) ); pot().clearSlots();
			Katana ka = new Katana(); ka.identify(); ka.collect(); com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab.currentPageIdx = 9; guide(); return; }
		if (rel && yp == k + 1){ shot( "guide", 1 ); coinFits( "합성 안내" ); Field lf = com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab.class.getDeclaredField( "list" ); lf.setAccessible( true ); ((com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) lf.get( tab )).scrollTo( 0, 1000 ); return; }
		if (rel && yp == k + 2){ shot( "guide", 2 ); closeAll(); Game.switchScene( GameScene.class ); return; }
		if (yp == ++k){ shot( "guide", 1 ); coinFits( "합성 안내" ); closeAll(); Messages.setup( Languages.ENGLISH ); guide(); return; }
		if (yp == ++k){ shot( "guide", 2 ); coinFits( "영어 합성 안내" ); closeAll(); Messages.setup( Languages.KOREAN ); com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab.currentPageIdx = 9; guide(); return; }
		if (yp == ++k){ ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> q = null; closeAll(); yLand = true; yp = 0; RunicBlade rb = new RunicBlade(); rb.identify(); com.shatteredpixel.shatteredpixeldungeon.items.quest.GolemHeart gh = new com.shatteredpixel.shatteredpixeldungeon.items.quest.GolemHeart(); rb.collect(); gh.collect(); yr[0] = new com.shatteredpixel.shatteredpixeldungeon.items.Item[]{ rb, gh }; Dungeon.gold = 300; Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
	}
	ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> fresh( com.shatteredpixel.shatteredpixeldungeon.items.Item[] a ){ ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.Item> r = new ArrayList<>(); for (com.shatteredpixel.shatteredpixeldungeon.items.Item i : a) r.add( (com.shatteredpixel.shatteredpixeldungeon.items.Item) Reflection.newInstance( i.getClass() ) ); return r; }
	com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab tab;
	void guide(){ final com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab t = tab = new com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab(); Window w = new Window(); int ww = 126, hh = 190; w.resize( ww, hh ); w.add( t ); t.setRect( 0, 0, ww, hh ); Game.scene().addToFront( w ); }

	//요그제바 전리품: 침식된 장비 셈·평타·능력·갑옷·다트 → 새 마법 막대 여섯 → 문구 검사·창 → 솥에서 합성 열 가지(재료 셋 포함) → 요그제바가 남기는 것 → 26층 연금술 방
	int rs = 0, ri = 0, rj = 0; Wand rw; String rlog;
	static final Class[] EW = { ErodedLongsword.class, ErodedBattleAxe.class, ErodedFlail.class, ErodedRunicBlade.class, ErodedAssassinsBlade.class, ErodedCrossbow.class, ErodedKatana.class, ErodedCrescentBlade.class };
	static final int[] ED = { 1, 1, 1, 1, 2, 1, 2, 1 };
	static final Class[] NW = { WandOfPrism.class, WandOfDestruction.class, WandOfLightAndDark.class, WandOfLightAndDark.class, WandOfLightAndDark.class, WandOfEarthCore.class, WandOfEarthCore.class, WandOfEarthCore.class, WandOfWorldTree.class, WandOfAbyss.class, WandOfAbyss.class };
	Item mk( Class c, int lvl ){ Item i = (Item) Reflection.newInstance( c ); if (lvl > 0) i.level( lvl ); i.identify(); if (i instanceof Wand){ ((Wand) i).updateLevel(); ((Wand) i).curCharges = ((Wand) i).maxCharges; } return i; }
	void crowd( Hero h, int hp ){ foes( h, 3, true, hp ); int[][] more = { { 2, 0 }, { 3, 2 } }; am = Arrays.copyOf( am, 5 ); for (int i = 0; i < 2; i++){ Mob m = new Rat(); m.pos = at( more[i][0], more[i][1] ); m.HT = m.HP = hp; m.state = m.PASSIVE; m.defenseSkill = 0; GameScene.add( m ); am[3+i] = m; } }
	void relicStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; rs++; int k = 0;
		if (rs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (rs == ++k){ h.lvl = 20; h.updateHT( true ); arena( h );
			for (int i = 0; i < EW.length; i++){ String r = ""; for (Class c : new Class[]{ EW[i].getSuperclass(), EW[i] }){ wield( h, c, 0 ); foes( h, 1, true, 1000000 ); for (Mob m : am) m.sprite.visible = false; int n = 600, roots = 0; double exp = 0; for (int q = 0; q < 20000; q++) exp += aw.damageRoll( h );
					for (int q = 0; q < n; q++){ h.belongings.weapon = aw; h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); if (am[0].buff( Roots.class ) != null){ roots++; am[0].buff( Roots.class ).detach(); } }
					r += "  " + aw.name() + " " + aw.tier + "티어 " + aw.min() + "~" + aw.max() + "(+10 " + aw.min( 10 ) + "~" + aw.max( 10 ) + ") 힘 " + aw.STRReq() + " 막기 " + aw.defenseFactor( h ) + " 굴림 " + Math.round( exp / 200 ) / 100f + " 맞은 평균 " + (1000000 - am[0].HP) / (float) n + " 터짐 " + roots + (aw instanceof Crossbow ? " 다트 " + ((Crossbow) aw).dartMin() + "~" + ((Crossbow) aw).dartMax() : ""); }
				log( "REL 셈" + r ); }
			foes( h, 1, false, 100000 ); Erosion.stack( am[0], 10 ); Erosion.stack( am[0], 10 ); Erosion.stack( am[0], 10 ); Erosion.stack( am[0], 10 ); log( "REL 네 겹 " + Erosion.weaken( am[0] ) + " " + am[0].buff( Erosion.class ).desc().replace( '\n', ' ' ) );
			DragonSlayer ds = new DragonSlayer(); String r = ""; for (Mob q : new Mob[]{ new DragonNestMobs.Whelp(), new DM300(), new Rat() }) r += " " + q.name() + "=" + ds.proc( h, q, 100 ); log( "REL 용살검 100 →" + r + " 관통 " + ds.armorPierce( h, am[0] ) );
			return; }
		//평타 다섯 번째에 터지는 그림
		if (rs == ++k){ foes( h, 1, ri == 7, 3000 ); wield( h, EW[ri], 0 ); for (int q = 0; q < 4; q++) Erosion.stack( am[0], 1 ); film( "hit" + ri, 6 ); waitUntil += 1500; a0 = astate( h ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); h.interrupt(); GameScene.handleCell( am[0].pos ); return; }
		if (rs == ++k){ live = 0; log( "REL 평타 " + aw.name() + ": " + a0 + " → " + astate( h ) ); if (++ri < 8) rs -= 2; else ri = 0; return; }
		if (rs == ++k){ foes( h, ED[ri], ED[ri] == 1, 500 ); wield( h, EW[ri], 2 ); Buff.affect( h, MeleeWeapon.Charger.class ).charges = 6; a0 = astate( h ); waitUntil += 1200; if (aw.targetingPrompt() == null) aw.execute( h, "ABILITY" ); else useAbility( h, EW[ri] == ErodedAssassinsBlade.class ? at( 0, 2 ) : am[0].pos ); return; }
		if (rs == ++k){ log( "REL 능력 " + aw.name() + " '" + Messages.get( aw, "ability_name" ) + "': " + a0 + "  →  " + astate( h ) + " 충전 " + h.buff( MeleeWeapon.Charger.class ).charges + " 차례=" + h.ready + buffsOf( h ) ); if (++ri < 8) rs -= 2; else { ri = 0; for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Invisibility || b instanceof Flail.SpinAbilityTracker || b instanceof Crossbow.ChargedShot) b.detach(); } return; }
		//쇠뇌 다트, 갑옷
		if (rs == ++k){ foes( h, 4, false, 5000 ); wield( h, ErodedCrossbow.class, 0 ); com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.Dart d = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.Dart(); d.quantity( 9 ).collect(); d.cast( h, am[0].pos ); waitUntil += 900; return; }
		if (rs == ++k){ log( "REL 다트 " + astate( h ) );
			ErodedScaleArmor ea = (ErodedScaleArmor) mk( ErodedScaleArmor.class, 3 ); h.belongings.armor = ea; ea.activate( h ); ((com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite) h.sprite).updateArmor(); foes( h, 1, false, 5000 ); String r = ""; for (int q = 0; q < 10; q++){ h.HP = h.HT; am[0].attack( h, 10, 0, Char.INFINITE_ACCURACY ); r += " " + am[0].HP + buffsOf( am[0] ) + (h.HT - h.HP > 0 ? "(-" + (h.HT - h.HP) + ")" : ""); if (am[0].buff( Roots.class ) != null) am[0].buff( Roots.class ).detach(); }
			log( "REL 갑옷 " + ea.title() + " 티어 " + ea.tier + " 방어 " + ea.DRMin() + "~" + ea.DRMax() + " 힘 " + ea.STRReq() + " 겉모습 " + ea.visualTier() + ":" + r ); h.HP = h.HT;
			ClassArmor ca = ClassArmor.upgrade( h, ea ); Bundle b = new Bundle(); b.put( "a", ca ); ClassArmor cb = (ClassArmor) again( b ).get( "a" ); log( "REL 영웅 갑옷 침식 " + ca.eroded() + " 저장 뒤 " + cb.eroded() + " 티어 " + cb.tier + " 설명에 있음 " + cb.info().contains( "침식" ) + " / 보통 갑옷 " + ClassArmor.upgrade( h, new PlateArmor() ).eroded() ); foes( h, 1, false, 500 ); return; }
		if (rs == ++k){ shot( "armor", 1 ); wield( h, Dagger.class, 0 ); return; }
		//마법 막대
		if (rs == ++k){ if (ri == 0 || NW[ri] != NW[ri-1]){ if (rw != null) rw.detachAll( h.belongings.backpack ); rw = (Wand) mk( NW[ri], 4 ); rw.collect(); String r = rw.title() + " " + rw.status() + " · " + rw.statsDesc().replace( '\n', ' ' ) + " 강화 " + rw.upgradeStat1( 5 ) + "/" + rw.upgradeStat2( 5 ) + "/" + rw.upgradeStat3( 5 ); log( "REL 막대 " + r ); }
			if (ri < 3 || ri > 7 || ri == 5){ h.pos = at( 0, 0 ); arena( h ); } if (ri < 3 || ri > 7 || ri == 5) crowd( h, ri == 10 ? 8 : 3000 ); if (ri == 8){ h.HP = h.HT / 2; }
			if (ri == 10) for (Mob m : am){ m.HT = 3000; }
			rw.curCharges = Math.max( rw.curCharges, 3 ); film( "wand" + (ri < 10 ? "0" : "") + ri, 9 ); a0 = astate( h ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Invisibility) b.detach(); rw.execute( h, "ZAP" ); GameScene.handleCell( am[ri == 7 ? 1 : 0].pos ); waitUntil += 1800; return; }
		if (rs == ++k){ live = 0; String extra = ""; for (Mob m : Dungeon.level.mobs) if (m instanceof WandOfLivingEarth.EarthGuardian || m instanceof WandOfRegrowth.Lotus) extra += " <" + m.name() + " " + m.HP + "/" + m.HT + ">"; if (h.buff( WandOfLivingEarth.RockArmor.class ) != null) extra += " 암석 장갑 " + h.buff( WandOfLivingEarth.RockArmor.class ).iconTextDisplay();
			log( "REL 쏨 " + ri + " " + rw.name() + ": " + a0 + "  →  " + astate( h ) + extra + " 충전 " + rw.status() + " 그림 " + rw.image() + " 차례 " + h.ready );
			for (Mob m : am) if (m.buff( Corruption.class ) != null) log( "REL 타락 깊음 " + m.buff( Corruption.class ).deep + " " + m.alignment + " " + m.HP + "/" + m.HT ); if (++ri < NW.length && ri != 8 && ri != 9) rs -= 2; return; }
		//8번째 앞: 수호자가 싸우게 몇 턴, 9번째 앞: 새싹 곁에서 쉬며 치유
		if (rs == ++k){ rj = 0; a0 = "HP " + h.HP; return; }
		if (rs == ++k){ if (rj == 0) shot( ri == 8 ? "guardian" : ri == 9 ? "sapling" : "after", 2 ); h.rest( false ); waitUntil -= 700; if (++rj < 14) rs--; else log( "REL 14턴 뒤 " + a0 + " → HP " + h.HP + " " + astate( h ) ); return; }
		if (rs == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof WandOfLivingEarth.EarthGuardian || m instanceof WandOfRegrowth.Lotus){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( m ) ); break; } return; }
		if (rs == ++k){ shot( "mob", 3 ); if (top() != null) coinFits( "몹 설명 " + ri ); closeAll(); for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof WandOfLivingEarth.EarthGuardian || m instanceof WandOfRegrowth.Lotus){ Bundle b = new Bundle(); b.put( "m", m ); Mob c = (Mob) again( b ).get( "m" ); log( "REL 저장 " + c.getClass().getSimpleName() + " " + c.HP + "/" + c.HT ); m.destroy(); m.sprite.killAndErase(); } h.HP = h.HT; for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof WandOfLivingEarth.RockArmor) b.detach(); if (ri < NW.length) rs -= 6; return; }
		//문구와 지팡이
		if (rs == ++k){ ArrayList<Item> all = new ArrayList<>(); for (Class c : EW) all.add( mk( c, 0 ) ); for (Class c : new Class[]{ ErodedScaleArmor.class, AbyssRoot.class, LightDarkShard.class, EarthCore.class, DragonSlayer.class, WandOfPrism.class, WandOfDestruction.class, WandOfLightAndDark.class, WandOfEarthCore.class, WandOfWorldTree.class, WandOfAbyss.class }) all.add( mk( c, 0 ) );
			for (Languages lang : new Languages[]{ Languages.ENGLISH, Languages.KOREAN }){ Messages.setup( lang ); int bad = 0; for (Item i : all){ String t = i.name() + i.info() + Messages.get( i, "discover_hint" ) + new Erosion().desc(); Item raw = (Item) Reflection.newInstance( i.getClass() ); t += raw.info(); if (i instanceof Wand){ MagesStaff ms = new MagesStaff( (Wand) i ); ms.identify(); t += ms.name() + ms.info() + Messages.get( i, "bmage_desc" ) + Messages.get( i, "eleblast_desc" ); if (lang == Languages.KOREAN) log( "REL 지팡이 " + ms.name() + " 원소 폭발=" + Synthesis.<Wand>rootOf( ((Wand) i).getClass() ).getSimpleName() ); } if (t.toLowerCase().contains( "no text" ) || t.contains( "%" ) && t.matches( "(?s).*%[0-9]*\\$?[ds].*" ) || t.contains( "%%" )){ bad++; log( "REL 문구 문제 " + i.getClass().getSimpleName() + ": " + t.replace( '\n', ' ' ) ); } if (lang == Languages.KOREAN) System.out.println( "   글 " + i.info().replace( '\n', ' ' ) ); } log( "REL 문구 " + lang + " " + all.size() + "종 문제 " + bad ); }
			rw.detachAll( h.belongings.backpack ); for (Item i : all) i.collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (rs == ++k){ shot( "bag", 1 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( WandOfLightAndDark.class ) ) ); return; }
		if (rs == ++k){ shot( "wnd", 6 ); coinFits( "빛과 어둠" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( ErodedCrossbow.class ) ) ); return; }
		if (rs == ++k){ shot( "wnd", 6 ); coinFits( "침식된 쇠뇌" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( AbyssRoot.class ) ) ); return; }
		if (rs == ++k){ shot( "wnd", 6 ); coinFits( "뿌리" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( ErodedScaleArmor.class ) ) ); return; }
		if (rs == ++k){ shot( "wnd", 6 ); coinFits( "침식된 갑옷" ); closeAll(); Messages.setup( Languages.ENGLISH ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( WandOfLightAndDark.class ) ) ); return; }
		if (rs == ++k){ shot( "wnd", 6 ); coinFits( "영어 빛과 어둠" ); closeAll(); Messages.setup( Languages.KOREAN ); return; }
		//합성
		if (rs == ++k){ for (Item i : h.belongings.backpack.items.toArray( new Item[0] )) if (!(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag)) i.detachAll( h.belongings.backpack );
			ScaleArmor sa = (ScaleArmor) mk( ScaleArmor.class, 4 ); sa.inscribe( new com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.Thorns() ); sa.affixSeal( new com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal() ); Longsword ls = (Longsword) mk( Longsword.class, 2 ); ls.enchant( new com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blazing() );
			yr = new Item[][]{ { mk( WandOfPrismaticLight.class, 3 ), mk( WandOfDisintegration.class, 6 ), new LightDarkShard() }, { mk( WandOfPrismaticLight.class, 1 ), new LightDarkShard() }, { mk( WandOfDisintegration.class, 1 ), new LightDarkShard() }, { mk( WandOfLivingEarth.class, 2 ), new EarthCore() }, { mk( WandOfRegrowth.class, 2 ), new EarthCore() }, { mk( WandOfCorruption.class, 2 ), new AbyssRoot() }, { ls, new AbyssRoot() }, { mk( Crossbow.class, 1 ), new AbyssRoot() }, { mk( CrescentBlade.class, 1 ), new AbyssRoot() }, { sa, new AbyssRoot() } };
			for (Item i : yr[0]) i.collect(); Dungeon.gold = 300; Dungeon.energy = 45; h.belongings.weapon = null; h.belongings.armor = null; Game.switchScene( AlchemyScene.class ); return; }
		if (rs == ++k){ Dungeon.level.locked = false; String r = ""; for (int n = 0; n < 6; n++){ for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) q.destroy(); YogDzewa y = new YogDzewa(); y.pos = at( 0, 0 ); GameScene.add( y ); if (n == 5) film( "yog", 6 ); y.die( null ); r += " ["; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) for (Item i : q.items) r += i.name() + "x" + i.quantity() + "@" + (q.pos % Dungeon.level.width() - ox) + "," + (q.pos / Dungeon.level.width() - oy) + " "; r += "]"; } log( "REL 요그제바가 남긴 것:" + r ); waitUntil += 1500; return; }
		if (rs == ++k){ live = 0; shot( "drops", 1 ); return; }
		if (rs == ++k){ //지팡이에 넣어 두 번 쏨
			h.pos = at( 0, 0 ); arena( h ); crowd( h, 3000 ); stf = new MagesStaff( (Wand) mk( WandOfLightAndDark.class, 3 ) ); stf.identify(); stf.collect(); stf.execute( h, "ZAP" ); GameScene.handleCell( am[0].pos ); waitUntil += 1200; return; }
		if (rs == ++k){ log( "REL 지팡이 빛 " + stf.status() + " " + astate( h ) ); stf.execute( h, "ZAP" ); GameScene.handleCell( am[0].pos ); waitUntil += 1200; return; }
		if (rs == ++k){ log( "REL 지팡이 어둠 " + stf.status() + " " + astate( h ) + " 다음=" + stf.info().contains( "다음 광선은 _빛_" ) ); labs = true; Game.switchScene( AlchemyScene.class ); }
	}
	//새 막대의 겉모습·이름 빛깔, 나락의 폭발(적 한가운데·빈 칸·끝내는 타락), 안내서의 '4티어 장비' 한 줄과 솥 채우기
	int wns = 0, wnj = 0;
	void pack( Hero h, int hp, boolean mid ){ int[][] c = { { 1, 0 }, { 0, -1 }, { 1, -1 }, { 2, 0 }, { 0, 1 }, { 2, 1 }, { 1, 3 } }; am = null; foes( h, 1, false, 1 ); am[0].destroy(); am[0].sprite.killAndErase(); am = new Mob[mid ? 7 : 6]; int n = 0; for (int i = mid ? 0 : 1; i < 7; i++){ Mob m = new Rat(); m.pos = at( c[i][0], c[i][1] ); m.HT = 3000; m.HP = hp; m.state = m.PASSIVE; m.defenseSkill = 0; GameScene.add( m ); am[n++] = m; } }
	void wandsStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; wns++; int k = 0;
		if (wns == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (wns == ++k){ h.lvl = 20; h.updateHT( true ); arena( h ); return; }
		if (wns == ++k){ h.pos = at( 0, 0 ); for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); m.sprite.killAndErase(); } pack( h, wnj == 2 ? 8 : 3000, wnj != 1 ); rw = (Wand) mk( wnj < 3 ? WandOfAbyss.class : wnj < 5 ? WandOfLightAndDark.class : WandOfPrism.class, 4 ); if (wnj == 4) rw = (Wand) h.belongings.getItem( WandOfLightAndDark.class ); else rw.collect(); a0 = astate( h ); film( "blast" + wnj, 9 ); rw.execute( h, "ZAP" ); GameScene.handleCell( at( 1, 0 ) ); waitUntil += 1800; return; }
		if (wns == ++k){ live = 0; log( "WND 쏨 " + wnj + " " + rw.name() + ": " + a0 + "  →  " + astate( h ) + " 충전 " + rw.status() ); if (wnj != 3) rw.detachAll( h.belongings.backpack ); int al = 0; for (Mob m : am) if (m.alignment == Char.Alignment.ALLY) al++; log( "WND 편이 된 적 " + al ); if (++wnj < 5) wns -= 2; return; }
		if (wns == ++k){ for (Class c : new Class[]{ WandOfLivingEarth.class, WandOfPrismaticLight.class, WandOfDisintegration.class, WandOfCorruption.class, WandOfPrism.class, WandOfDestruction.class, WandOfLightAndDark.class, WandOfEarthCore.class, WandOfWorldTree.class, WandOfAbyss.class }) mk( c, 0 ).collect(); WandOfLightAndDark d = new WandOfLightAndDark(); d.identify(); Field f = WandOfLightAndDark.class.getDeclaredField( "dark" ); f.setAccessible( true ); f.set( d, true ); Bundle b = new Bundle(); b.put( "w", d ); ((Item) again( b ).get( "w" )).collect(); stf = new MagesStaff( (Wand) mk( WandOfEarthCore.class, 3 ) ); stf.identify(); stf.collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		Item[] show = { h.belongings.getItem( WandOfLivingEarth.class ), h.belongings.getItem( WandOfEarthCore.class ), stf, h.belongings.getItem( WandOfPrism.class ), h.belongings.getItem( WandOfAbyss.class ), h.belongings.getItem( WandOfAbyss.class ) };
		if (wns == ++k){ if (wnj < 100){ shot( "bag", 1 ); wnj = 100; } else { shot( "info", 9 ); coinFits( "정보 " + show[wnj-101].name() ); } closeAll(); if (wnj == 105) Messages.setup( Languages.ENGLISH ); if (wnj < 106){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, show[wnj-100] ) ); wnj++; wns--; } else Messages.setup( Languages.KOREAN ); return; }
		if (wns == ++k){ //도감에서 눌렀을 때
			com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.setSeen( WandOfEarthCore.class ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingGridPane g = new com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingGridPane(); Method am2 = null; Class cat = com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.class; for (Method q : cat.getDeclaredMethods()) if (q.getName().equals( "addGridItems" )) am2 = q; am2.setAccessible( true ); ArrayList<Class<?>> one = new ArrayList<>(); one.add( WandOfEarthCore.class ); am2.invoke( null, g, one ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingGridPane.GridItem it = (com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingGridPane.GridItem) ((ArrayList) cf( g, "items" )).get( 0 ); it.setRect( 0, 0, 17, 17 ); it.onClick( 5, 5 ); return; }
		if (wns == ++k){ shot( "catalog", 1 ); closeAll(); for (Item i : h.belongings.backpack.items.toArray( new Item[0] )) if (!(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag)) i.detachAll( h.belongings.backpack ); h.belongings.weapon = (Longsword) mk( Longsword.class, 1 ); Flail cu = new Flail(); cu.cursed = cu.cursedKnown = true; cu.collect(); new Katana().collect(); new Greatsword().identify().collect(); new AbyssRoot().collect(); Dungeon.gold = 5000; Dungeon.energy = 45; Game.switchScene( AlchemyScene.class ); return; }
	}
	String slots() throws Exception { String r = ""; for (Object o : (Object[]) pf( "inputs" )){ Item i = (Item) cf( o, "item" ); if (i != null) r += " [" + i.title() + (i.isEquipped( Dungeon.hero ) ? " 장착!" : "") + "]"; } return r + " 단추 " + ((com.watabou.noosa.Gizmo) ((Object[]) pf( "combines" ))[0]).active; }
	void tier4Step() throws Exception {
		waitUntil = System.currentTimeMillis() + 900; yp++; int k = 0; Hero h = Dungeon.hero; com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab.currentPageIdx = 9;
		ArrayList<Item> t4 = null; int rows = 0; for (ArrayList<Item> e : Synthesis.examples()) if (e != null){ rows++; if (e.get( 0 ) instanceof Synthesis.AnyTier4) t4 = e; }
		if (yp == ++k){ waitUntil += 900; return; }
		if (yp == ++k){ pot().populate( t4, h.belongings ); log( "T4 안내서 " + rows + "줄, 넣을 만한 것이 없을 때 솥:" + slots() ); pot().clearSlots(); guide(); return; }
		if (yp == ++k){ shot( "guide", 1 ); coinFits( "합성 안내" ); Field lf = com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab.class.getDeclaredField( "list" ); lf.setAccessible( true ); ((com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) lf.get( tab )).scrollTo( 0, 1000 ); return; }
		if (yp == ++k){ shot( "guide", 9 ); closeAll(); mk( CrescentBlade.class, 2 ).collect(); guide(); Field lf = com.shatteredpixel.shatteredpixeldungeon.windows.WndJournal.AlchemyTab.class.getDeclaredField( "list" ); lf.setAccessible( true ); ((com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) lf.get( tab )).scrollTo( 0, 1000 ); return; }
		if (yp == ++k){ shot( "guide", 9 ); closeAll(); Game.scene().addToFront( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( t4.get( 0 ) ) ); return; }
		if (yp == ++k){ shot( "tier", 9 ); coinFits( "4티어 장비" ); closeAll(); Game.scene().addToFront( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( new Synthesis().sampleOutput( t4 ) ) ); return; }
		if (yp == ++k){ shot( "tier", 9 ); coinFits( "침식된 장비" ); closeAll(); Messages.setup( Languages.ENGLISH ); Game.scene().addToFront( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( new Synthesis().sampleOutput( t4 ) ) ); return; }
		if (yp == ++k){ shot( "tier", 9 ); log( "T4 영어 " + t4.get( 0 ).name() + ": " + t4.get( 0 ).info() ); closeAll(); Messages.setup( Languages.KOREAN ); pot().populate( t4, h.belongings ); return; }
		if (yp == ++k){ shot( "pot", 9 ); log( "T4 언월도가 있을 때 솥:" + slots() ); call( pot(), AlchemyScene.class, "combine", new Class[]{ int.class }, 0 ); return; }
		if (yp == ++k){ shot( "pot", 9 ); String r = ""; for (Item i : h.belongings) r += " " + i.title() + (i.isEquipped( h ) ? "(장착)" : ""); log( "T4 합성 뒤 가방:" + r ); finishAll(); }
	}
	//도적 세 번째 전직 자객: 전직 → 창 → 열네 가지 효과(보통·기습, 기름 둘) → 실제 평타 → 짜내기 → 겹쳐 바르기 → 저장·바꿔 들기 → 쓰러뜨려 얻기·풀에서 씨앗 → 면역 적·보스 → 문구
	int os = 0, oj = 0; OilKit ok;
	void coat( Hero h, BladeOil.Kind k, boolean plant ){ BladeOil.coat( h, BladeOil.weapon( h ), k, plant ); }
	String coats( Hero h ){ String r = ""; for (BladeOil c : BladeOil.weapon( h ).coats) r += " " + c.title() + (c.plant ? "(식물)" : "") + c.left; for (Buff b : h.buffs()) if (b instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.OilSheen) r += " [버프 " + b.name() + " " + b.iconTextDisplay() + "]"; return r; }
	void clickOil( String cls, int n ) throws Exception { Field bf = com.shatteredpixel.shatteredpixeldungeon.windows.WndOilKit.class.getDeclaredField( "body" ); bf.setAccessible( true ); Field mf = Group.class.getDeclaredField( "members" ); mf.setAccessible( true ); int i = 0; for (Object o : ((ArrayList) mf.get( bf.get( top() ) )).toArray()) if (o != null && o.getClass().getSimpleName().equals( cls ) && i++ == n){ Method m = o.getClass().getDeclaredMethod( "onClick" ); m.setAccessible( true ); m.invoke( o ); return; } log( "OIL 단추 못 찾음 " + cls + n ); }
	void oilStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; os++; int k = 0; BladeOil.Kind[] all = BladeOil.Kind.values();
		if (os == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (os == ++k){ h.lvl = 20; h.updateHT( true ); h.HP = h.HT; arena( h ); TengusMask tm = new TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (os == ++k){ shot( "mask", 1 ); coinFits( "전직 고르기" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.ROGUE, HeroSubClass.CUTTHROAT ) ); return; }
		if (os == ++k){ shot( "info", 1 ); coinFits( "자객 설명" ); closeAll(); h.belongings.getItem( TengusMask.class ).execute( h, "WEAR" ); return; }
		if (os == ++k){ tap( text( top(), "_자객_" ) != null ? "_자객_" : "자객" ); return; }
		if (os == ++k){ tap( "예, 결정했습니다" ); waitUntil += 1500; return; }
		if (os == ++k){ closeAll(); if (h.subClass != HeroSubClass.CUTTHROAT){ log( "OIL 창으로 못 고름 → 직접" ); h.subClass = HeroSubClass.CUTTHROAT; Talent.initSubclassTalents( h ); OilKit.grant( h ); } ok = h.belongings.getItem( OilKit.class ); String r = ""; for (Item i : h.belongings) r += " " + i.name() + "x" + i.quantity(); log( "OIL 전직=" + h.subClass + " 특성 " + h.talents.get( 2 ) + " 짐승 " + ok.animal + " 식물 " + ok.plant + " 퀵슬롯 " + Dungeon.quickslot.getSlot( ok ) + " 가방" + r ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, ok ) ); return; }
		if (os == ++k){ shot( "kit", 1 ); coinFits( "기름 추출 세트" ); closeAll(); ok.execute( h, "COAT" ); return; }
		if (os == ++k){ shot( "wnd", 9 ); coinFits( "처음 창" ); closeAll(); for (BladeOil.Kind q : all) if (q.source != null) ((Item) Reflection.newInstance( q.source )).quantity( 2 ).collect(); ok.animal = 12; ok.chosen = BladeOil.Kind.HOLY; ok.usePlant = true; coat( h, BladeOil.Kind.FIRE, false ); ok.execute( h, "COAT" ); return; }
		if (os == ++k){ shot( "wnd", 9 ); coinFits( "씨앗 모두·바꿔 바르기" ); closeAll(); BladeOil.weapon( h ).coats.clear(); BladeOil.refresh( h ); ok.chosen = BladeOil.Kind.GOO; ok.execute( h, "COAT" ); return; }
		if (os == ++k){ shot( "wnd", 9 ); coinFits( "구의 점액" ); closeAll();
			wield( h, Longsword.class, 0 ); h.STR = 20;
			for (BladeOil.Kind q : all) for (int pl = 0; pl < 2; pl++) { if (q == BladeOil.Kind.GOO && pl == 1) continue; String r = "";
				for (int su = 0; su < 2; su++){ foes( h, 1, false, 100000 ); am[0].state = am[0].HUNTING; BladeOil.weapon( h ).coats.clear(); coat( h, q, pl == 1 ); h.HP = h.HT / 2; int hp0 = h.HP, n = 0; long dmg = 0; Field sf = Mob.class.getDeclaredField( "enemySeen" ); sf.setAccessible( true );
					int first = BladeOil.weapon( h ).coats.get( 0 ).left; String b1 = "";
					while (!BladeOil.weapon( h ).coats.isEmpty() && n < 60){ sf.set( am[0], su == 0 ); am[0].fieldOfView = null; int e0 = am[0].HP; h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); dmg += e0 - am[0].HP; n++; if (n == 1){ b1 = buffsOf( am[0] ) + " / 나" + buffsOf( h ); for (Buff b : am[0].buffs()) if (b.icon() != 127 && b.iconTextDisplay().length() > 0) b1 += " " + b.iconTextDisplay(); } for (Buff b : am[0].buffs().toArray( new Buff[0] )) if (b instanceof Paralysis){ b1 += "*"; b.detach(); } if (Dungeon.level.distance( h.pos, am[0].pos ) > 1){ b1 += ">" + Dungeon.level.distance( h.pos, am[0].pos ); am[0].pos = at( -1, 0 ); am[0].sprite.place( am[0].pos ); } }
					r += "  " + (su == 0 ? "보통" : "기습") + " " + first + "회→" + n + "번, 평균 " + dmg / n + ", 회복 " + (h.HP - hp0) + " 첫 타:" + b1; for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Bless || b instanceof Adrenaline) b.detach(); }
				log( "OIL " + q.title() + (pl == 1 ? "(식물)" : "") + " '" + BladeOil.effect( h, q, pl == 1 ) + "'" + r ); }
			return; }
		//실제로 눌러서: 불꽃(보통), 독(투명해져 기습)
		if (os == ++k){ foes( h, 1, false, 500 ); wield( h, Dagger.class, 0 ); coat( h, BladeOil.Kind.FIRE, false ); film( "fire", 7 ); a0 = astate( h ) + coats( h ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); h.interrupt(); GameScene.handleCell( am[0].pos ); waitUntil += 1200; return; }
		if (os == ++k){ live = 0; log( "OIL 평타 " + a0 + " → " + astate( h ) + coats( h ) ); shot( "buff", 1 ); foes( h, 1, false, 500 ); coat( h, BladeOil.Kind.VENOM, true ); Buff.prolong( h, Invisibility.class, 10f ); film( "venom", 7 ); a0 = astate( h ) + coats( h ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); h.interrupt(); GameScene.handleCell( am[0].pos ); waitUntil += 1200; return; }
		if (os == ++k){ live = 0; log( "OIL 기습 " + a0 + " → " + astate( h ) + coats( h ) );
			//짜내기
			String r = ""; ok.animal = ok.plant = 0; for (Item i : new Item[]{ new com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat(), new com.shatteredpixel.shatteredpixeldungeon.items.food.StewedMeat(), new com.shatteredpixel.shatteredpixeldungeon.items.food.Butter(), new com.shatteredpixel.shatteredpixeldungeon.items.food.Berry(), new com.shatteredpixel.shatteredpixeldungeon.items.food.Blandfruit(), new com.shatteredpixel.shatteredpixeldungeon.plants.Icecap.Seed(), new com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat(), new com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat() }){ i.collect(); Item it = h.belongings.getItem( i.getClass() ); int q0 = it.quantity(); call( ok, OilKit.class, "press", new Class[]{ Hero.class, Item.class }, h, it ); Item left = h.belongings.getItem( i.getClass() ); r += " " + i.name() + "→" + ok.animal + "/" + ok.plant + "(" + q0 + "→" + (left == null ? 0 : left.quantity()) + ")"; }
			log( "OIL 짜내기 짐승/식물" + r ); return; }
		//창에서 눌러 바르기: 식물 기름 → 서리 → 바르기 (씨앗·기름이 하나씩 줄고, 한 턴 뒤 다시 움직일 수 있어야 함)
		if (os == ++k){ BladeOil.weapon( h ).coats.clear(); BladeOil.refresh( h ); ok.usePlant = false; ok.chosen = BladeOil.Kind.PLAIN; ok.execute( h, "COAT" ); return; }
		if (os == ++k){ clickOil( "OilTab", 1 ); clickOil( "MixCell", 2 ); log( "OIL 창에서 고름 " + ok.chosen + " 식물=" + ok.usePlant ); return; }
		if (os == ++k){ a0 = "기름 " + ok.animal + "/" + ok.plant + " 서리 씨앗 " + h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.plants.Icecap.Seed.class ).quantity(); tap( "바르기" ); waitUntil += 1500; return; }
		if (os == ++k){ Item se = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.plants.Icecap.Seed.class ); log( "OIL 눌러 바름: " + a0 + " → 기름 " + ok.animal + "/" + ok.plant + " 서리 씨앗 " + (se == null ? 0 : se.quantity()) + coats( h ) + " 차례=" + h.ready + " 창=" + what() ); ok.animal = 5; ok.execute( h, "COAT" ); return; }
		if (os == ++k){ tap( "짜내기" ); return; }
		if (os == ++k){ log( "OIL 짜내기 단추 → " + what() ); closeAll(); return; }
		if (os == ++k){ ok.execute( h, "PRESS" ); return; }
		if (os == ++k){ shot( "press", 1 ); closeAll(); h.talents.get( 2 ).put( Talent.LAYERED_COAT, 1 ); h.talents.get( 2 ).put( Talent.CLINGING_BLEND, 3 ); h.talents.get( 2 ).put( Talent.OPEN_WOUNDS, 3 ); wield( h, Longsword.class, 0 ); String r = " 짐승 " + BladeOil.hits( h, BladeOil.Kind.FIRE, false ) + " 식물 " + BladeOil.hits( h, BladeOil.Kind.FIRE, true ) + " 점액 " + BladeOil.hits( h, BladeOil.Kind.GOO, false ); for (int i = 1; i <= 2; i++){ h.talents.get( 2 ).put( Talent.CLINGING_BLEND, i ); r += " | +" + i + " " + BladeOil.hits( h, BladeOil.Kind.FIRE, false ) + "/" + BladeOil.hits( h, BladeOil.Kind.FIRE, true ); } h.talents.get( 2 ).put( Talent.CLINGING_BLEND, 3 );
			coat( h, BladeOil.Kind.FROST, true ); coat( h, BladeOil.Kind.GOO, false ); r += " | 겹" + coats( h ); foes( h, 1, false, 5000 ); h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); r += " → 한 대 뒤" + coats( h ) + " 적" + buffsOf( am[0] ); coat( h, BladeOil.Kind.HOLY, false ); r += " → 셋째를 바름" + coats( h ); log( "OIL 특성" + r );
			Bundle b = new Bundle(); b.put( "w", aw ); b.put( "k", ok ); Bundle c = again( b ); MeleeWeapon w2 = (MeleeWeapon) c.get( "w" ); String z = ""; for (BladeOil o : w2.coats) z += " " + o.title() + o.left; OilKit k2 = (OilKit) c.get( "k" ); log( "OIL 저장" + z + " 세트 " + k2.animal + "/" + k2.plant + " " + k2.chosen + " 설명에 있음=" + w2.info().contains( "발려" ) );
			ok.chosen = BladeOil.Kind.FIRE; ok.execute( h, "COAT" ); return; }
		if (os == ++k){ shot( "wnd", 9 ); coinFits( "겹쳐 바른 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( aw ) ); return; }
		if (os == ++k){ shot( "sword", 1 ); closeAll(); Dagger d = new Dagger(); d.identify(); d.collect(); MeleeWeapon old = aw; String r = coats( h ); d.doEquip( h ); waitUntil += 700; r += " → 단검 들기" + coats( h ); log( "OIL 바꿔 들기" + r ); return; }
		if (os == ++k){ log( "OIL 단검 든 뒤 버프" + coats( h ) ); aw.doEquip( h ); return; }
		if (os == ++k){ log( "OIL 다시 장검" + coats( h ) );
			//쓰러뜨려 얻기
			String r = ""; Class[] mc = { Rat.class, Bat.class, Brute.class, Skeleton.class, Golem.class, Slime.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Succubus.class }; for (Class q : mc){ int n = 0; for (int i = 0; i < 200; i++){ ok.animal = 0; OilKit.onKill( (Mob) Reflection.newInstance( q ) ); n += ok.animal; } r += " " + ((Mob) Reflection.newInstance( q )).name() + " " + n; } ok.animal = 5; log( "OIL 200마리씩 쓰러뜨려 얻은 기름" + r );
			//풀에서 씨앗
			for (HeroSubClass sc : new HeroSubClass[]{ HeroSubClass.ASSASSIN, HeroSubClass.CUTTHROAT }){ h.subClass = sc; int n = 0; for (int i = 0; i < 4000; i++){ Level.set( h.pos, Terrain.HIGH_GRASS ); com.shatteredpixel.shatteredpixeldungeon.levels.features.HighGrass.trample( Dungeon.level, h.pos ); for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList().toArray( new com.shatteredpixel.shatteredpixeldungeon.items.Heap[0] )){ for (Item i2 : q.items) if (i2 instanceof com.shatteredpixel.shatteredpixeldungeon.plants.Plant.Seed) n++; q.destroy(); } } log( "OIL 풀 4000칸 " + sc + " 씨앗 " + n ); }
			return; }
		if (os == ++k){ arena( h ); int bad = 0; for (Class q : new Class[]{ Goo.class, Golem.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental.FireElemental.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental.FrostElemental.class, Skeleton.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Statue.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Succubus.class }) for (BladeOil.Kind o : all){ try { for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } Mob m = q == com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Statue.class ? com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Statue.random() : (Mob) Reflection.newInstance( q ); m.pos = at( -1, 0 ); GameScene.add( m ); m.HT = m.HP = 9000; wield( h, Longsword.class, 0 ); h.HP = h.HT; coat( h, o, true ); for (int i = 0; i < 12; i++){ m.pos = at( -1, 0 ); h.attack( m, 1, 0, Char.INFINITE_ACCURACY ); if (q == Goo.class && o == BladeOil.Kind.VANISH && m.pos != at( -1, 0 )) log( "OIL 구가 날아감!" ); } } catch (Throwable e){ bad++; log( "OIL 오류 " + q.getSimpleName() + " " + o + " " + e ); e.printStackTrace( System.out ); } } log( "OIL 면역 적·보스 오류 " + bad ); for (int bs = 0; bs < 2; bs++){ foes( h, 1, false, 9000 ); h.pos = at( -5, 0 ); h.sprite.place( h.pos ); Mob m = am[0]; if (bs == 1){ m.destroy(); m.sprite.killAndErase(); m = new Goo(); m.HT = m.HP = 9000; GameScene.add( m ); } int n = 0; String far = ""; for (int i = 0; i < 40; i++){ m.pos = at( -4, 0 ); m.sprite.place( m.pos ); if (BladeOil.weapon( h ).coats.isEmpty() || BladeOil.weapon( h ).coats.get( 0 ).kind != BladeOil.Kind.VANISH){ BladeOil.weapon( h ).coats.clear(); coat( h, BladeOil.Kind.VANISH, false ); } h.attack( m, 1, 0, Char.INFINITE_ACCURACY ); int d = Dungeon.level.distance( h.pos, m.pos ); if (d > 1){ n++; if (n < 6) far += " " + d; } } log( "OIL 소실 " + m.name() + " 40번 가운데 " + n + "번, 거리" + far ); m.destroy(); m.sprite.killAndErase(); } Dungeon.level.locked = false; return; }
		if (os == ++k){ closeAll(); for (Languages lang : new Languages[]{ Languages.ENGLISH, Languages.KOREAN }){ Messages.setup( lang ); int bad = 0; for (BladeOil.Kind o : all) for (int pl = 0; pl < 2; pl++){ String t = o.title() + BladeOil.effect( h, o, pl == 1 ) + ok.info(); if (t.toLowerCase().contains( "no text" ) || t.matches( "(?s).*%[0-9]*\\$?[ds].*" ) || t.contains( "%%" )){ bad++; log( "OIL 문구 문제 " + o + " " + t ); } } log( "OIL 문구 " + lang + " 문제 " + bad ); } Messages.setup( Languages.ENGLISH ); wield( h, Longsword.class, 0 ); ok.plant = 4; ok.chosen = BladeOil.Kind.HOLY; coat( h, BladeOil.Kind.VENOM, true ); ok.execute( h, "COAT" ); return; }
		if (os == ++k){ shot( "wnd", 9 ); coinFits( "영어 창" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.ROGUE, HeroSubClass.CUTTHROAT ) ); return; }
		if (os == ++k){ shot( "info", 2 ); coinFits( "영어 자객 설명" ); closeAll(); Messages.setup( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (os == ++k){ ok.chosen = BladeOil.Kind.VENOM; ok.execute( h, "COAT" ); return; }
		if (os == ++k){ shot( "wnd", 9 ); coinFits( "가로 창" ); closeAll(); finishAll(); }
	}
	Window anyWindow() throws Exception { Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true ); Window w = null; for (Object o : (ArrayList) f.get( Game.scene() )) if (o instanceof Window) w = (Window) o; return w; }
	//맵 맨 가장자리에 붙어 바깥쪽으로 피의 칼날·박쥐 떼·피의 창 던지기 (길이 영웅 칸 하나뿐이라 튕기던 자리)
	int es = 0;
	void edgeStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 1800; Level l = Dungeon.level; int w = l.width(), k = 0; es++;
		if (es == ++k){ lanceGear( h ); for (Mob m : l.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } return; }
		com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill[] sk = { com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.SLASH, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.SWARM };
		if (es <= 1 + 12){ int i = es - 2, side = i / 3; int[] from = { 1 + 10 * w, w - 2 + 10 * w, 10 + w, 10 + (l.height() - 2) * w }, to = { 10 * w, w - 1 + 10 * w, 10, 10 + (l.height() - 1) * w };
			vg.fillLife(); Level.set( from[side], Terrain.EMPTY ); l.buildFlagMaps(); h.pos = from[side]; h.sprite.place( h.pos ); Dungeon.observe(); h.next();
			log( "EDGE " + sk[i % 3] + " " + from[side] + "→" + to[side] + " 길 " + new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, to[side], com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica.PROJECTILE ).path.size() + "칸 차례=" + h.ready + " 생명력 " + vg.status() ); vHow = "EDGE " + sk[i % 3]; vg.use( sk[i % 3] ); GameScene.handleCell( to[side] ); return; }
		log( "EDGE 끝 차례=" + h.ready + " 생명력 " + vg.status() ); next();
	}

	//소환사 새 그림(검은 후드 로브): 지역마다 바닥 위에서 대기·고유 대기 셋·걷기·공격·읽기·조작·떠오르기·쓰러짐, 초상화, 저장 목록과 영웅 선택 화면
	int rb = 0, menuStage = 0; long menuAt = 0;
	void robeStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 2600; rb++; int k = 0; com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite hs = (com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite) h.sprite; boolean first = list.get( idx ).name.startsWith( "p03" );
		if (rb == ++k){ h.HP = h.HT; waitUntil += 1500; log( "ROBE " + h.heroClass.hdSheet() + " 배율 " + hs.scale.x + " 몸 " + hs.bodyWidth() + "x" + hs.bodyHeight() + " 방어구 " + h.belongings.armor ); return; }
		if (rb == ++k){ shot( "map", 1 ); rose( h ); return; }
		if (rb == ++k){ film( "idle", 8 ); return; }
		if (!first){ if (rb == ++k){ live = 0; rb = 0; next(); return; } }
		for (int i = 0; i < 3; i++) if (rb == ++k){ film( "sp" + i, 20 ); hs.playSpecial( i ); return; }
		if (rb == ++k){ film( "walk", 14 ); h.interrupt(); GameScene.handleCell( at( 4, 2 ) ); return; }
		if (rb == ++k){ film( "back", 14 ); GameScene.handleCell( at( -4, 2 ) ); return; }
		if (rb == ++k){ dummy = new Rat(); dummy.HT = dummy.HP = 4000; dummy.pos = at( -3, 2 ); dummy.state = dummy.PASSIVE; GameScene.add( dummy ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); film( "attack", 10 ); GameScene.handleCell( dummy.pos ); return; }
		if (rb == ++k){ com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMagicMapping sc = new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMagicMapping(); sc.identify(); sc.collect(); film( "read", 14 ); sc.execute( h, "READ" ); return; }
		if (rb == ++k){ film( "operate", 10 ); h.sprite.operate( h.pos ); return; }
		if (rb == ++k){ Buff.prolong( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Levitation.class, 6 ); film( "fly", 10 ); GameScene.handleCell( at( 0, 2 ) ); return; }
		if (rb == ++k){ live = 0; Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class ).setShield( 20 ); Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning.class ).reignite( h ); film( "fx", 4 ); return; }
		if (rb == ++k){ for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning) b.detach(); film( "die", 18 ); h.sprite.die(); return; }
		live = 0; h.sprite.idle(); rb = 0; if (idx == list.size() - 1 || true){ if (list.size() > 1 && idx < list.size() - 1){ next(); return; } menuAt = System.currentTimeMillis() + 3000; Dungeon.saveAll(); ShatteredPixelDungeon.switchNoFade( TitleScene.class ); }
	}

	//기사단장·마도사 새 도트: 갑옷 단계 일곱을 차례로 입혀 서기·걷기·공격, 읽기·조작·날기·쓰러짐, 저장 목록·영웅 선택 화면(세로·가로)
	int kp = 0, kpName = 0;
	void knightPxStep( Hero h ) throws Exception {
		if (kpName > 0){ knightPxName( h ); return; }
		waitUntil = System.currentTimeMillis() + 2400; int k = 0; com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite hs = (com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite) h.sprite; boolean first = list.get( idx ).name.startsWith( "n03" ); kp++;
		Class[] ar = { null, com.shatteredpixel.shatteredpixeldungeon.items.armor.ClothArmor.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.LeatherArmor.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.MailArmor.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.ScaleArmor.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.PlateArmor.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.WarriorArmor.class };
		if (kp == ++k){ h.HP = h.HT; rose( h ); waitUntil += 1200; log( "KPX " + h.heroClass.spritesheet() + " 층 " + Dungeon.depth ); return; }
		if (kp == ++k){ shot( "map", 1 ); return; }
		for (int i = 0; i < 7; i++){
			if (!first && i != 1 && i != 5) continue;
			if (kp == ++k){ if (ar[i] == null) h.belongings.armor = null; else { com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor a = (com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor) Reflection.newInstance( ar[i] ); a.identify(); h.belongings.armor = a; } hs.updateArmor(); hs.idle(); film( "t" + i + "idle", 4 ); return; }
			if (kp == ++k){ film( "t" + i + "walk", 8 ); h.interrupt(); GameScene.handleCell( at( i % 2 == 0 ? 3 : -3, 0 ) ); return; }
		}
		if (!first){ live = 0; kp = 0; next(); return; }
		if (kp == ++k){ dummy = new Rat(); dummy.HT = dummy.HP = 4000; dummy.pos = at( 1, 0 ); dummy.state = dummy.PASSIVE; GameScene.add( dummy ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); film( "attack", 10 ); GameScene.handleCell( dummy.pos ); return; }
		if (kp == ++k){ com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMagicMapping sc = new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMagicMapping(); sc.identify(); sc.collect(); film( "read", 10 ); sc.execute( h, "READ" ); return; }
		if (kp == ++k){ film( "operate", 6 ); h.sprite.operate( h.pos ); return; }
		if (kp == ++k){ Buff.prolong( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Levitation.class, 6 ); film( "fly", 6 ); GameScene.handleCell( at( -2, 0 ) ); return; }
		if (kp == ++k){ film( "die", 8 ); h.sprite.die(); return; }
		live = 0; h.sprite.idle(); kp = 0; com.shatteredpixel.shatteredpixeldungeon.items.armor.ClothArmor c = new com.shatteredpixel.shatteredpixeldungeon.items.armor.ClothArmor(); c.identify(); h.belongings.armor = c; hs.updateArmor(); if (idx < list.size() - 1){ next(); return; }
		knightPxName( h );
	}
	void knightPxName( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 2400; kpName++;
		if (kpName == 1){                                                       //전직한 뒤의 이름: 기사단장·마도사는 그대로, 나머지는 전직 이름
			waitUntil += 1500; h.subClass = h.heroClass.subClasses()[0]; log( "NAME 전직 " + h.subClass.title() + " / 이름 " + h.className() + " / 기록 " + com.shatteredpixel.shatteredpixeldungeon.AnotherMode.className( h.heroClass, h.subClass, true ) + (h.className().equals( com.shatteredpixel.shatteredpixeldungeon.AnotherMode.title( h.heroClass ) ) ? " OK" : " 틀림") );
			for (HeroClass c : HeroClass.values()) for (int a = 0; a < 2; a++){ if (a == 1 && !com.shatteredpixel.shatteredpixeldungeon.AnotherMode.supported( c )) continue; com.shatteredpixel.shatteredpixeldungeon.AnotherMode.lookOverride = a == 1; com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass sb = c.subClasses()[0]; com.shatteredpixel.shatteredpixeldungeon.AnotherMode.lookOverride = null; log( "NAME " + c + (a == 1 ? " 어나더" : "") + " → " + com.shatteredpixel.shatteredpixeldungeon.AnotherMode.className( c, sb, a == 1 ) ); }
			GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero() ); return;
		}
		if (kpName == 2){ shot( "wndhero", 1 ); return; }
		menuCls = h.heroClass; menuAt = System.currentTimeMillis() + 3000; Dungeon.saveAll(); ShatteredPixelDungeon.switchNoFade( TitleScene.class );
	}

	//사람처럼 마구 누르기: 차례와 상관없이 빠른 사용 버튼·적·빈 칸·기술 창·퀵슬롯을 누름 (성배를 퀵슬롯에서 뺐다 넣었다, 황금 몹·챔피언·상태 이상·한꺼번에 많은 적)
	boolean mk; long mkNext, mkEnd, wndAt; int mkTaps, mkLances, mkKills;
	void tapWorld( int cell ){ PointF p = com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap.tileCenterToWorld( cell ); press( com.watabou.noosa.Camera.main, p.x, p.y, com.watabou.input.PointerEvent.Type.DOWN ); press( com.watabou.noosa.Camera.main, p.x, p.y, com.watabou.input.PointerEvent.Type.UP ); }
	void tapUi( com.watabou.noosa.ui.Component c ){ com.watabou.noosa.Camera cam = c.camera(); if (cam == null) return; press( cam, c.centerX(), c.centerY(), com.watabou.input.PointerEvent.Type.DOWN ); press( cam, c.centerX(), c.centerY(), com.watabou.input.PointerEvent.Type.UP ); }
	void monkey() throws Exception {
		if (!mk || !(Game.scene() instanceof GameScene) || leaving || Dungeon.hero == null || Dungeon.hero.sprite == null || System.currentTimeMillis() < mkNext) return;
		Hero h = Dungeon.hero; mkNext = System.currentTimeMillis() + 25 + Random.Int( 150 ); mkTaps++;
		if (h.HP < h.HT / 2) h.HP = h.HT; if (Random.Int( 12 ) == 0) vg.fillLife();
		Window w = top(); if (w == null) wndAt = System.currentTimeMillis(); else if (System.currentTimeMillis() - wndAt > 900){ closeAll(); wndAt = System.currentTimeMillis(); vHow = "창 닫기"; return; }
		int c = Random.Int( 100 );
		if (w instanceof com.shatteredpixel.shatteredpixeldungeon.windows.WndGrailSkills){ Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true ); for (Object o : new ArrayList<Object>( (ArrayList) f.get( w ) )) if (o instanceof com.shatteredpixel.shatteredpixeldungeon.windows.WndGrailSkills.SkillButton){ Field sf = o.getClass().getDeclaredField( "skill" ); sf.setAccessible( true ); if (sf.get( o ) == com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE){ vHow = "창에서 피의 창 누름"; tapUi( (com.watabou.noosa.ui.Component) o ); return; } } }
		if (c < 34){ vHow = "빠른 사용 버튼 ready=" + h.ready; if (com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator.instance != null) tapUi( com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator.instance ); }
		else if (c < 68){ ArrayList<Mob> vis = new ArrayList<>(); for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (Dungeon.level.heroFOV[m.pos] && m.isAlive()) vis.add( m ); if (vis.isEmpty()) return; Mob m = Random.element( vis ); vHow = "적 누름 " + m.getClass().getSimpleName() + "@" + m.pos + " 영웅@" + h.pos + " ready=" + h.ready; tapWorld( m.pos ); }
		else if (c < 76){ int cell = h.pos + (Random.Int( 9 ) - 4) + (Random.Int( 9 ) - 4) * Dungeon.level.width(); if (cell < 0 || cell >= Dungeon.level.length() || Dungeon.level.getTransition( cell ) != null) return; vHow = "빈 칸 누름 " + cell; tapWorld( cell ); }
		else if (c < 84){ if (h.ready && w == null){ vHow = "기술 창 열기"; vg.execute( h, "SKILL" ); } }
		else if (c < 90){ int sl = Dungeon.quickslot.getSlot( vg ); Field f = QuickSlotButton.class.getDeclaredField( "instance" ); f.setAccessible( true ); QuickSlotButton[] q = (QuickSlotButton[]) f.get( null ); if (sl != -1 && q[sl] != null){ vHow = "퀵슬롯 " + sl; tapUi( q[sl] ); } }
		else if (c < 93){ if (Dungeon.quickslot.contains( vg )) Dungeon.quickslot.clearItem( vg ); else Dungeon.quickslot.setSlot( 1, vg ); com.shatteredpixel.shatteredpixeldungeon.items.Item.updateQuickslot(); vHow = "퀵슬롯 바꾸기"; }
		else if (c < 96){ if (h.ready && w == null){ h.rest( false ); h.next(); } }
		else { vHow = "조준한 채 다른 기술"; if (h.ready && w == null) vg.use( Random.element( new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill[]{ com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.SLASH, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.SWARM, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.CHARM, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.DRAIN, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.MIST } ) ); }
	}
	void monkeyStep( Hero h ) throws Exception {
		Level l = Dungeon.level; waitUntil = System.currentTimeMillis() + 1800 + Random.Int( 1500 );
		if (vl == -1 || System.currentTimeMillis() > mkEnd){
			mk = false; closeAll(); GameScene.cancel(); if (vl == -1){ lanceGear( h ); if (idx % 4 >= 2){ h.talents.get( 1 ).put( Talent.BLOOD_LANCE, 1 ); com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfWealth rw = new com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfWealth(); rw.level( 5 ); rw.identify(); h.belongings.ring = rw; rw.activate( h ); } }
			else log( "VM 누름 " + mkTaps + " 창 던짐 " + mkLances + " 쓰러뜨림 " + (Statistics.enemiesSlain - mkKills) + " 레벨 " + h.lvl );
			vl++; if (vl >= VL.length){ vl = -1; next(); return; }
			vReady = false; Dungeon.challenges = (VL[vl][0] == 1 ? Challenges.INVERTED_DUNGEON : 0) | (list.get( idx ).strong ? Challenges.STRONGER_BOSSES | Challenges.CHAMPION_ENEMIES : 0); Routes.caves = Routes.Caves.GNOLL_EMPIRE; l.locked = false; mkEnd = Long.MAX_VALUE;
			for (Buff b : h.buffs()) if (b instanceof LockedFloor || b.type == Buff.buffType.NEGATIVE) b.detach();
			to( VL[vl][1], true ); return; }
		if (!vReady){ vReady = true; h.lvl = 12; h.updateHT( true ); h.HT = h.HP = 500; mkTaps = 0; mkKills = Statistics.enemiesSlain; mkEnd = System.currentTimeMillis() + 32000; mk = true; Arrays.fill( l.mapped, true ); GameScene.updateFog(); log( "VM 층 " + (VL[vl][0] == 1 ? "뒤집힌 " : "보통 ") + Dungeon.depth + " " + l.getClass().getSimpleName() ); }
		h.buff( Hunger.class ).satisfy( 100 ); h.HT = 500; if (Random.Int( 3 ) == 0) shot( "M" + vl, 2 );
		//영웅 둘레에 적을 한 무리 (황금·챔피언·불붙은 것까지)
		Class[] kinds = { Gnoll.class, GnollExile.class, GnollScout.class, GnollJavelineer.class, ScrapGnoll.class, GnollCenturion.class, Brute.class, ArmoredBrute.class, Shaman.RedShaman.class, Shaman.BlueShaman.class, Shaman.PurpleShaman.class, Bat.class, Spinner.class, Crab.class, WarDrum.class, GnollCage.class };
		if (l.mobs.size() < 45){ PathFinder.buildDistanceMap( h.pos, l.passable, 6 ); ArrayList<Integer> near = new ArrayList<>(); for (int i = 0; i < l.length(); i++) if (PathFinder.distance[i] <= 6 && PathFinder.distance[i] > 1 && Actor.findChar( i ) == null && !l.avoid[i] && l.getTransition( i ) == null) near.add( i );
			for (int i = 0; i < 6 && !near.isEmpty(); i++){ Mob m = (Mob) Reflection.newInstance( kinds[Random.Int( kinds.length )] ); if (m instanceof GnollCage) ((GnollCage) m).beast = Random.Int( 3 ); m.pos = near.remove( Random.Int( near.size() ) ); m.HP = Math.max( 1, m.HT / (1 + Random.Int( 8 )) ); GameScene.add( m ); if (m instanceof GnollProp) continue; int z = Random.Int( 10 ); if (z == 0) Buff.affect( m, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.GoldenEnemy.class ); else if (z == 1) Buff.affect( m, (Class) Random.element( new Class[]{ ChampionEnemy.Blazing.class, ChampionEnemy.Projecting.class, ChampionEnemy.AntiMagic.class, ChampionEnemy.Giant.class, ChampionEnemy.Blessed.class, ChampionEnemy.Growing.class } ) ); else if (z == 2) Buff.affect( m, Burning.class ).reignite( m ); if (z < 7) m.beckon( h.pos ); } }
		if (h.ready && Random.Int( 4 ) == 0){ ArrayList<Mob> far = new ArrayList<>(); for (Mob m : l.mobs) if (!(m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC)) far.add( m ); if (!far.isEmpty()){ Mob m = Random.element( far ); ArrayList<Integer> spots = new ArrayList<>(); for (int i = 0; i < l.length(); i++) if (l.passable[i] && !l.avoid[i] && Actor.findChar( i ) == null && l.distance( i, m.pos ) <= 4 && !l.invalidHeroPos( i ) && l.getTransition( i ) == null) spots.add( i ); if (!spots.isEmpty()){ h.pos = Random.element( spots ); h.sprite.place( h.pos ); Dungeon.observe(); GameScene.updateFog(); h.checkVisibleMobs(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); } } }
	}

	//모든 문구 훑기: 아이템·버프·몹·소환수·특성·전직·갑옷 기술의 설명을 만들어 보고(빠진 문구·깨진 % 찾기) 창 높이를 잰 뒤, 모드에서 만든 창을 하나씩 띄워 넘침을 재고 찍음 (전사로 시작해 창마다 직업을 바꿈)
	int tx = 0, ti = 0; ArrayList<Class> tcl; TreeMap<Integer, String> tallW = new TreeMap<>(); int tn = 0, tbad = 0, terr = 0;
	boolean broken( String t ){ return t == null || t.contains( "!!!" ) || t.toLowerCase().contains( "no text found" ) || t.contains( "%%" ) || t.matches( "(?s).*%[0-9]*\\$?[.0-9]*[dsf].*" ); }
	void see( String who, String t ){ tn++; if (broken( t )){ tbad++; log( "TEXT 문제 " + who + " → " + (t == null ? "null" : t.replace( '\n', ' ' )) ); } }
	void tall( String who, Window w ) throws Exception { Field fh = Window.class.getDeclaredField( "height" ), fw = Window.class.getDeclaredField( "width" ); fh.setAccessible( true ); fw.setAccessible( true ); int hh = fh.getInt( w ); tallW.put( hh * 10000 + (tn % 10000), who + " " + fw.getInt( w ) + "x" + hh ); w.destroy(); }
	ArrayList<Class> allClasses() throws Exception {
		ArrayList<Class> r = new ArrayList<>(); java.io.File src = new java.io.File( Dungeon.class.getProtectionDomain().getCodeSource().getLocation().toURI() ); ArrayList<String> names = new ArrayList<>();
		if (src.isFile()){ java.util.zip.ZipFile z = new java.util.zip.ZipFile( src ); for (java.util.Enumeration<? extends java.util.zip.ZipEntry> e = z.entries(); e.hasMoreElements();) names.add( e.nextElement().getName() ); z.close(); }
		else { final int cut = src.getPath().length() + 1; ArrayList<java.io.File> q = new ArrayList<>(); q.add( src ); while (!q.isEmpty()){ java.io.File f = q.remove( 0 ); if (f.isDirectory()) q.addAll( Arrays.asList( f.listFiles() ) ); else names.add( f.getPath().substring( cut ).replace( '\\', '/' ) ); } }
		Collections.sort( names );
		for (String n : names) if (n.endsWith( ".class" ) && n.contains( "shatteredpixeldungeon/" ) && (n.contains( "/items/" ) || n.contains( "/actors/" ) || n.contains( "/plants/" ))) try { Class c = Class.forName( n.substring( 0, n.length() - 6 ).replace( '/', '.' ), false, AutoPlay.class.getClassLoader() ); if (!java.lang.reflect.Modifier.isAbstract( c.getModifiers() ) && !c.isAnonymousClass() && (Item.class.isAssignableFrom( c ) || Buff.class.isAssignableFrom( c ) || Mob.class.isAssignableFrom( c ))) r.add( c ); } catch (Throwable e){ }
		return r;
	}
	void textOne( Hero h, Class c ) throws Exception {
		Object o; try { java.lang.reflect.Constructor k = c.getDeclaredConstructor(); k.setAccessible( true ); o = k.newInstance(); } catch (Throwable e){ return; }
		String who = c.getName().substring( c.getName().indexOf( "dungeon." ) + 8 );
		try {
			if (o instanceof Item){ Item i = (Item) o; for (int pass = 0; pass < 2; pass++){ see( who + " 이름", i.name() ); see( who, i.info() ); if (i.isIdentified()) break; i.identify( false ); } for (String a : i.actions( h )) see( who + " 동작 " + a, i.actionName( a, h ) ); tall( "아이템 " + i.name(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( i ) ); }
			else if (o instanceof Buff){ Buff b = (Buff) o; b.target = h; if (b.icon() == com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator.NONE) return; see( who + " 이름", b.name() ); see( who, b.desc() ); tall( "버프 " + b.name(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( b ) ); }
			else { Mob m = (Mob) o; see( who + " 이름", m.name() ); see( who, m.info() ); if (m.spriteClass != null){ Method q = m.getClass().getMethod( "sprite" ); tall( "몹 " + m.name(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( m ) ); } }
		} catch (Throwable e){ terr++; StackTraceElement[] st = e.getStackTrace(); System.out.println( "   못 만듦 " + who + " " + e + " " + (st.length > 0 ? st[0] : "") ); }
	}
	void as( Hero h, HeroClass c, HeroSubClass s, boolean another ){ h.heroClass = c; h.subClass = s; h.another = another; Talent.initClassTalents( h ); if (s != HeroSubClass.NONE) Talent.initSubclassTalents( h ); }
	void snap( String name ) throws Exception { shot( name, 1 ); if (top() != null) coinFits( name ); closeAll(); }
	com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane scroll( Group g ) throws Exception { Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true ); for (Object o : (ArrayList) f.get( g )){ if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) return (com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) o; if (o instanceof Group){ com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane s = scroll( (Group) o ); if (s != null) return s; } } return null; }
	void info( Item i ){ i.identify( false ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( i ) ); }
	void textStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; lastReal = System.currentTimeMillis(); tx++; int k = 0;
		if (tx == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (tx == ++k){ h.lvl = 20; h.updateHT( true ); h.HP = h.HT; arena( h ); tcl = allClasses(); log( "TEXT 클래스 " + tcl.size() ); return; }
		if (tx == ++k){ as( h, HeroClass.DUELIST, HeroSubClass.CHAMPION, false ); long t0 = System.currentTimeMillis(); while (ti < tcl.size() && System.currentTimeMillis() - t0 < 4000) textOne( h, tcl.get( ti++ ) ); waitUntil = 0; if (ti < tcl.size()) tx--; return; }
		if (tx == ++k){
			for (Talent q : Talent.values()) try { see( "특성 " + q, q.title() ); see( "특성 " + q, q.desc( false ) ); see( "특성 " + q, q.desc( true ) ); tall( "특성 " + q.title(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoTalent( q, 1, null ) ); } catch (Throwable e){ terr++; System.out.println( "   못 만듦 특성 " + q + " " + e ); }
			for (HeroClass c : HeroClass.values()){ see( "직업 " + c, c.title() ); see( "직업 " + c, c.desc() ); see( "직업 " + c, c.shortDesc() ); for (HeroSubClass s : c.subClasses()){ see( "전직 " + s, s.title() + s.shortDesc() + s.desc() ); tall( "전직 " + s.title(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( c, s ) ); } for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility a : c.armorAbilities()){ see( "갑옷 기술 " + a.name(), a.name() + a.desc() ); tall( "갑옷 기술 " + a.name(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoArmorAbility( c, a ) ); } }
			log( "TEXT 모두 " + tn + " 문제 " + tbad + " 못 만듦 " + terr + " 화면 높이 " + PixelScene.uiCamera.height ); int n = 0; for (Map.Entry<Integer, String> e : tallW.descendingMap().entrySet()) if (n++ < 40) System.out.println( "   높이 " + e.getValue() ); return; }
		//창 하나씩
		if (tx == ++k){ as( h, HeroClass.ELEMENTALIST, HeroSubClass.SPIRIT_CONTRACTOR, false ); ForestWand fw = new ForestWand(); fw.identify(); fw.collect(); fw.slots[0] = ForestWand.Spirit.LIFE; fw.slots[ForestWand.CENTER] = ForestWand.Spirit.UNDINE; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndForestWand( fw ) ); return; }
		if (tx == ++k){ snap( "forest" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( new ItemSpriteOf( h.belongings.getItem( ForestWand.class ) ), "정령술", Messages.get( com.shatteredpixel.shatteredpixeldungeon.windows.WndForestWand.class, "help" ) + "\n" + Messages.get( com.shatteredpixel.shatteredpixeldungeon.windows.WndForestWand.class, "help_contractor" ) ) ); return; }
		if (tx == ++k){ snap( "foresthelp" ); info( h.belongings.getItem( ForestWand.class ) ); return; }
		if (tx == ++k){ snap( "wand" ); as( h, HeroClass.MAGIC_KNIGHT, HeroSubClass.STARLIGHT_KNIGHT, false ); StarEther se = Buff.affect( h, StarEther.class ); se.gain( 60 ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndEtherArts( se ) ); return; }
		if (tx == ++k){ snap( "ether" ); EtherClay cl = new EtherClay(); cl.identify(); h.belongings.weapon = cl; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndFormQuick( cl ) ); return; }
		if (tx == ++k){ snap( "formquick" ); info( h.belongings.weapon ); return; }
		if (tx == ++k){ snap( "clay" ); for (Buff b : h.buffs( StarEther.class )) b.detach(); as( h, HeroClass.GAMBLER, HeroSubClass.HIGH_ROLLER, false ); Dungeon.gold = 5000; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSlots( Buff.affect( h, HighRollerSlots.class ) ) ); return; }
		if (tx == ++k){ snap( "slots" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndPlatinumShop() ); return; }
		if (tx == ++k){ snap( "platinum" ); com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck gd = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck(); gd.identify(); gd.collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndDeckCards( gd ) ); return; }
		if (tx == ++k){ snap( "deck" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck() ); return; }
		if (tx == ++k){ snap( "deckinfo" ); for (Buff b : h.buffs( HighRollerSlots.class )) b.detach(); as( h, HeroClass.GAMBLER, HeroSubClass.FATE_DEALER, false ); Buff.affect( h, LuckyChips.class ).chips = 60; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGacha( lc( h ) ) ); return; }
		if (tx == ++k){ snap( "gacha" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGachaInfo( lc( h ).themeSlots()[0] ) ); return; }
		if (tx == ++k){ shot( "gachainfo", 9 ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane sp = scroll( top() ); if (sp != null) sp.scrollTo( 0, sp.content().height() - sp.height() ); return; }
		if (tx == ++k){ shot( "gachainfo", 9 ); coinFits( "뽑기 정보" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGachaInfo( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner.AUCTION ) ); return; }
		if (tx == ++k){ snap( "auction" ); as( h, HeroClass.GAMBLER, HeroSubClass.FATE_DEALER, true ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGachaInfo( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner.TABLE ) ); return; }
		if (tx == ++k){ snap( "master" ); for (Buff b : h.buffs( LuckyChips.class )) b.detach(); as( h, HeroClass.TAMER, HeroSubClass.COMMANDER, false ); book( h ); h.belongings.weapon = null; tamerCap.collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer( tamerCap ) ); return; }
		if (tx == ++k){ snap( "tamer" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tamerCap, tamerCap.stored.get( 2 ) ) ); return; }
		if (tx == ++k){ snap( "partner" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndTeach( tamerCap, tamerCap.stored.get( 2 ), false ) ); return; }
		if (tx == ++k){ snap( "teach" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndTeach( tamerCap, tamerCap.stored.get( 2 ), true ) ); return; }
		if (tx == ++k){ snap( "teachgen" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndCommand( Buff.affect( h, CommandOrders.class ) ) ); return; }
		if (tx == ++k){ snap( "command" ); info( tamerCap ); return; }
		if (tx == ++k){ snap( "capsule" ); for (Buff b : h.buffs( CommandOrders.class )) b.detach(); as( h, HeroClass.TAMER, HeroSubClass.NONE, true ); tamerCap.detachAll( h.belongings.backpack ); book( h ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSummonBook( vaultCap ) ); return; }
		if (tx == ++k){ snap( "sbook" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( vaultCap, bm[1] ) ); return; }
		if (tx == ++k){ snap( "summon" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndTeach( vaultCap, bm[3], false ) ); return; }
		if (tx == ++k){ snap( "summonteach" ); fitAll(); TreeMap<String, String> bd = new TreeMap<>(); Field wf = Window.class.getDeclaredField( "width" ), hf = Window.class.getDeclaredField( "height" ); wf.setAccessible( true ); hf.setAccessible( true ); int tl = 0; h.another = false;
			for (Class c : new Class[]{ Rat.class, Snake.class, Gnoll.class, Swarm.class, Crab.class, Slime.class, Skeleton.class, Thief.class, DM100.class, Guard.class, Necromancer.class, Bat.class, Brute.class, Shaman.RedShaman.class, Spinner.class, Ghoul.class, Warlock.class, Monk.class, Golem.class, RipperDemon.class, Succubus.class, Eye.class, Scorpio.class, GnollCenturion.class, ArmoredStatue.class, Mimic.class, Piranha.class, Wraith.class }) try { Mob m = TamerPartner.create( c, 28, 900 + tn++, null, false, null ); tamerCap.stored.add( m ); for (int e = 0; e < 3; e++){ Window q = e == 2 ? new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tamerCap, m ) : new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndTeach( tamerCap, m, e == 1 ); fits( q, wf.getInt( q ), hf.getInt( q ), m.name() + e, bd ); if (hf.getInt( q ) > tl) tl = hf.getInt( q ); q.destroy(); } tamerCap.stored.remove( m ); } catch (Throwable e){ log( "TAMER 못 만듦 " + c + " " + e ); }
			log( "TAMER 창 가장 높이 " + tl + " 넘침 " + bd ); h.another = true; info( h.belongings.weapon ); return; }
		if (tx == ++k){ snap( "tome" ); new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage().identify( false ).quantity( 12 ).collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndContract( (com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome) h.belongings.weapon ) ); return; }
		if (tx == ++k){ snap( "contract" ); info( new ContractSeal() ); return; }
		if (tx == ++k){ snap( "seal" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoTalent( Talent.CRYSTAL_ECHO, 1, null ) ); return; }
		if (tx == ++k){ snap( "talent" ); as( h, HeroClass.VAMPIRE, HeroSubClass.NONE, false ); com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail cg = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail(); cg.identify(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGrailSkills( cg, h, false ) ); return; }
		if (tx == ++k){ snap( "grail" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail() ); return; }
		if (tx == ++k){ snap( "grailinfo" ); as( h, HeroClass.DUELIST, HeroSubClass.NONE, false ); Excalibur ex = new Excalibur(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndExcaliburSeal( ex ) ); return; }
		if (tx == ++k){ snap( "excalibur" ); info( new Excalibur() ); return; }
		if (tx == ++k){ snap( "excaliburinfo" ); info( new StormAegis() ); return; }
		if (tx == ++k){ snap( "stormaegis" ); info( new FourTigerSword() ); return; }
		if (tx == ++k){ snap( "saingeom" ); info( new WandOfAbyss() ); return; }
		if (tx == ++k){ snap( "abyss" ); Routes.chooseThen( new com.watabou.utils.Callback(){ public void call(){} }, false ); return; }
		if (tx == ++k){ snap( "routes" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( com.shatteredpixel.shatteredpixeldungeon.ui.Icons.CHALLENGE_COLOR.get(), Messages.get( Challenges.class, "inverted_dungeon" ), Messages.get( Challenges.class, "inverted_dungeon_desc" ) ) ); return; }
		if (tx == ++k){ snap( "challenge" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( HeroClass.MAGIC_KNIGHT ) ); return; }
		if (tx == ++k){ shot( "heroinfo", 9 ); coinFits( "영웅 정보" ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane sp = scroll( top() ); if (sp != null) sp.scrollTo( 0, sp.content().height() - sp.height() ); return; }
		if (tx == ++k){ shot( "heroinfo", 9 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( HeroClass.VAMPIRE ) ); return; }
		if (tx == ++k){ shot( "heroinfo", 9 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.MAGIC_KNIGHT, HeroSubClass.FORM_KNIGHT ) ); return; }
		if (tx == ++k){ snap( "subclass" ); int before = tbad; for (HeroClass c : new HeroClass[]{ HeroClass.WARRIOR, HeroClass.MAGE }){ as( h, c, HeroSubClass.NONE, true ); see( "어나더 " + c, AnotherMode.title( c ) + AnotherMode.shortDesc( c ) + AnotherMode.desc( c ) );
			for (HeroSubClass s : c.subClasses()){ see( "전직 " + s, s.title() + s.shortDesc() + s.desc() ); tall( "전직 " + s.title(), new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( c, s ) ); }
			for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility q : c.armorAbilities()){ see( "갑옷 " + q.name(), q.name() + q.shortDesc() + q.desc() ); System.out.println( "   갑옷 " + q.name() + " · " + q.shortDesc().replace( '\n', ' ' ) ); for (Talent t : q.talents()) see( "특성 " + t, t.title() + t.desc() ); } }
			for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell q : com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.values()) see( "마법 " + q, q.title() + q.desc( h, 3 ) ); for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt q : com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.values()) see( "검술 " + q, q.title() + q.desc( h ) );
			log( "TEXT 어나더 둘 문제 " + (tbad - before) ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		//가로 화면에서 두세 줄로 펴지는 창
		if (tx == ++k){ closeAll(); as( Dungeon.hero, HeroClass.TAMER, HeroSubClass.NONE, true ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndTeach( vaultCap, bm[3], false ) ); waitUntil += 600; return; }
		if (tx == ++k){ snap( "landteach" ); com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail cg = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail(); cg.identify(); as( Dungeon.hero, HeroClass.VAMPIRE, HeroSubClass.NONE, false ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGrailSkills( cg, Dungeon.hero, false ) ); waitUntil += 600; return; }
		if (tx == ++k){ snap( "landgrail" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndExcaliburSeal( new Excalibur() ) ); waitUntil += 600; return; }
		if (tx == ++k){ snap( "landexcalibur" ); String[] o = new String[9]; for (int i = 0; i < 9; i++) o[i] = "고를 것 " + (i + 1); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions( "고르기", "가로 화면에서 단추가 많은 창은 두 줄로 나뉩니다.", o ) ); waitUntil += 600; return; }
		if (tx == ++k){ snap( "landoptions" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndContract( new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome() ) ); waitUntil += 600; return; }
		if (tx == ++k){ snap( "landcontract" ); finishAll(); }
	}
	static class ItemSpriteOf extends com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite { ItemSpriteOf( Item i ){ super( i ); } }

	//조선 무기(당파·편곤·사인검)와 침식된 편곤: 셈(방어력 없는 적·단단한 적·언데드·악마) → 결투가 능력 → 눌러 때리기 → 석상 → 점토 → 합성·저장·씻기·나올 확률 → 창
	int js = 0, ji = 0; static final Class[] JW = { Dangpa.class, Pyeongon.class, FourTigerSword.class, ErodedPyeongon.class }, JC = { Sword.class, ChainSickle.class, Longsword.class, CrescentBlade.class, Greatsword.class, HorseCleaver.class };
	Mob target( final int dr, Class c ){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } Mob m = c == null ? new Rat(){ @Override public int drRoll(){ return dr; } } : (Mob) Reflection.newInstance( c ); m.pos = at( -1, 0 ); m.state = m.PASSIVE; m.defenseSkill = 0; GameScene.add( m ); m.HT = m.HP = 1000000; return m; }
	double mean( Hero h, Class c, int lvl, int dr, Class foe ){ wield( h, c, lvl ); Mob m = target( dr, foe ); m.sprite.visible = false; int n = 400; for (int i = 0; i < n; i++){ h.attack( m, 1, 0, Char.INFINITE_ACCURACY ); for (Buff b : m.buffs().toArray( new Buff[0] )) b.detach(); } double r = (1000000 - m.HP) / (double) n; m.destroy(); m.sprite.killAndErase(); return Math.round( r * 100 ) / 100.; }
	void joseonStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; js++; int k = 0;
		if (js == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (js == ++k){ h.lvl = 20; h.updateHT( true ); arena( h ); h.pos = at( -2, 0 ); h.sprite.place( h.pos ); return; }
		if (js == ++k){ ArrayList<Class> all = new ArrayList<>( Arrays.asList( JW ) ); all.addAll( Arrays.asList( JC ) ); for (Class c : Arrays.asList( all.get( ji ) )) for (int lv = 0; lv <= 6; lv += 6){ wield( h, c, lv ); String r = "JOS 셈 " + aw.name() + "+" + lv + " " + aw.tier + "티어 " + aw.min() + "~" + aw.max() + " 힘 " + aw.STRReq(); r += " 맨몸 " + mean( h, c, lv, 0, null ) + " 방어10 " + mean( h, c, lv, 10, null ) + " 해골 " + mean( h, c, lv, 0, Skeleton.class ) + " 서큐버스 " + mean( h, c, lv, 0, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Succubus.class ); log( r ); lastReal = System.currentTimeMillis(); } if (++ji < all.size()) js--; else ji = 0; return; }
		if (js == ++k){ for (Class c : JW){ wield( h, c, 0 ); Mob m = target( 0, null ); m.sprite.visible = false; int we = 0, da = 0, n = 600; for (int i = 0; i < n; i++){ h.attack( m, 1, 0, Char.INFINITE_ACCURACY ); if (m.buff( Weakness.class ) != null) we++; if (m.buff( Daze.class ) != null) da++; for (Buff b : m.buffs().toArray( new Buff[0] )) if (!(b instanceof Erosion)) b.detach(); } log( "JOS 확률 " + aw.name() + " 약화 " + we + " 멍해짐 " + da + " /" + n + " 침식=" + (m.buff( Erosion.class ) != null) ); m.destroy(); m.sprite.killAndErase(); }
			//사인검이 해로운 효과를 하나만 씻는지, 저장
			wield( h, FourTigerSword.class, 0 ); Mob m = target( 0, null ); Buff.prolong( h, Weakness.class, 50 ); Buff.prolong( h, Blindness.class, 50 ); Buff.prolong( h, Vulnerable.class, 50 ); String r = ""; for (int i = 1; i <= 8; i++){ int bad = 0; for (Buff b : h.buffs()) if (b.type == Buff.buffType.NEGATIVE) bad++; aw.proc( h, m, 100 ); int now = 0; for (Buff b : h.buffs()) if (b.type == Buff.buffType.NEGATIVE) now++; r += " " + i + ":" + bad + "→" + now; } for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE) b.detach(); aw.proc( h, m, 100 ); aw.proc( h, m, 100 ); Bundle b = new Bundle(); b.put( "w", aw ); MeleeWeapon w2 = (MeleeWeapon) again( b ).get( "w" ); r += " | 두 번 때리고 저장 → " + w2.proc( h, m, 100 ) + "," + w2.proc( h, m, 100 ) + "," + w2.proc( h, m, 100 ); log( "JOS 사인검 씻기" + r );
			//나올 확률과 합성
			for (int t = 2; t <= 4; t++){ TreeMap<String, Integer> got = new TreeMap<>(); com.shatteredpixel.shatteredpixeldungeon.items.Generator.Category cat = com.shatteredpixel.shatteredpixeldungeon.items.Generator.wepTiers[t]; for (int i = 0; i < 3000; i++){ String z = com.shatteredpixel.shatteredpixeldungeon.items.Generator.random( cat ).getClass().getSimpleName(); got.put( z, got.containsKey( z ) ? got.get( z ) + 1 : 1 ); } log( "JOS 나올 확률 " + (t + 1) + "티어 " + got ); }
			Pyeongon py = new Pyeongon(); py.level( 3 ); py.identify(); ArrayList<Item> in = new ArrayList<>(); in.add( py ); in.add( new AbyssRoot() ); Synthesis sy = new Synthesis(); boolean okk = sy.testIngredients( in ); Item out = okk ? sy.brew( in ) : null; log( "JOS 합성 " + okk + " → " + (out == null ? "-" : out.title() + " " + ((MeleeWeapon) out).tier + "티어 " + ((MeleeWeapon) out).min() + "~" + ((MeleeWeapon) out).max()) + " 안내서 줄 " + Synthesis.examples().size() );
			return; }
		if (js == ++k){ foes( h, 1, true, 500 ); wield( h, JW[ji], 2 ); Buff.affect( h, MeleeWeapon.Charger.class ).charges = 6; if (JW[ji] == FourTigerSword.class) Buff.prolong( h, Weakness.class, 20 ); a0 = astate( h ); film( "ab" + ji, 9 ); useAbility( h, am[0].pos ); waitUntil += 1500; return; }
		if (js == ++k){ live = 0; log( "JOS 능력 " + aw.name() + " '" + Messages.get( aw, "ability_name" ) + "' 고르기=" + aw.targetingPrompt() + ": " + a0 + " → " + astate( h ) + " 영웅" + buffsOf( h ) + " 충전 " + h.buff( MeleeWeapon.Charger.class ).charges + " 차례=" + h.ready ); if (++ji < JW.length) js -= 2; else ji = 0; return; }
		if (js == ++k){ wield( h, JW[ji], 0 ); foes( h, 1, true, 3000 ); if (JW[ji] == FourTigerSword.class) for (int q = 0; q < 3; q++) aw.proc( h, am[0], 1 ); Random.pushGenerator( 4 ); film( "hit" + ji, 7 ); waitUntil += 1500; a0 = astate( h ); call( h, Hero.class, "checkVisibleMobs", new Class[0] ); h.interrupt(); GameScene.handleCell( am[0].pos ); return; }
		if (js == ++k){ live = 0; try { Random.popGenerator(); } catch (Exception e){ } log( "JOS 평타 " + aw.name() + ": " + a0 + " → " + astate( h ) ); if (++ji < JW.length) js -= 2; else ji = 0; return; }
		if (js == ++k){ for (int i = 0; i < 3; i++){ foes( h, 2, false, 500 ); Statue st = new Statue(); Field wf = Statue.class.getDeclaredField( "weapon" ); wf.setAccessible( true ); wf.set( st, Reflection.newInstance( JW[i] ) ); st.pos = at( -1, 0 ); st.HT = st.HP = 500; st.state = st.PASSIVE; GameScene.add( st ); for (int q = 0; q < 12; q++){ h.HP = h.HT; st.attack( h, 1, 0, Char.INFINITE_ACCURACY ); } log( "JOS 석상 " + ((Item) wf.get( st )).name() + ": 영웅 " + h.HP + "/" + h.HT + buffsOf( h ) ); h.HP = h.HT; for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE) b.detach(); st.destroy(); st.sprite.killAndErase(); }
			foes( h, 1, true, 100000 ); String r = ""; for (int i = 0; i < 3; i++){ EtherClay cl = new EtherClay(); cl.shape( JW[i] ); r += " " + (EtherClay.formImage( (MeleeWeapon) Reflection.newInstance( JW[i] ) ) - com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.ETHER_FORM_FIRST) + ":" + EtherForms.typeOf( (MeleeWeapon) Reflection.newInstance( JW[i] ) ) + ":" + cl.proc( h, am[0], 100 ); if (i == 2) GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, cl ) ); } log( "JOS 점토" + r ); return; }
		if (js == ++k){ shot( "clay", 1 ); closeAll(); for (Class c : JW){ MeleeWeapon m = (MeleeWeapon) Reflection.newInstance( c ); m.identify(); m.collect( h.belongings.backpack ); } GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (js == ++k){ shot( "bag", 1 ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( JW[ji] ) ) ); return; }
		if (js == ++k){ shot( "wnd", 9 ); coinFits( ((Item) Reflection.newInstance( JW[ji] )).name() ); closeAll(); if (++ji < JW.length) js -= 2; else { ji = 0; Messages.setup( Languages.ENGLISH ); } return; }
		if (js == ++k){ for (Class c : JW){ MeleeWeapon m = (MeleeWeapon) Reflection.newInstance( c ); m.identify(); System.out.println( "   EN " + m.name() + " · " + m.info().replace( '\n', ' ' ) ); } GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( FourTigerSword.class ) ) ); return; }
		if (js == ++k){ shot( "en", 1 ); coinFits( "영어 사인검" ); closeAll(); Messages.setup( Languages.KOREAN ); for (Class c : JW){ MeleeWeapon m = (MeleeWeapon) Reflection.newInstance( c ); m.identify(); System.out.println( "   KO " + m.name() + " · " + m.info().replace( '\n', ' ' ) ); } Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (js == ++k){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( FourTigerSword.class ) ) ); return; }
		if (js == ++k){ shot( "land", 1 ); coinFits( "가로 사인검" ); closeAll(); }
		finishAll();
	}
	//뱀파이어 피의 창: 놀 제국(보통 11~15층, 뒤집힌 던전 진행도 11~15)의 모든 적에게 여러 방법(빠른 사용 버튼·기술 창·퀵슬롯·엉뚱한 칸)으로 던짐
	int vl = -1, vn = 0, vSince = 0; boolean vReady; com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail vg; Mob vt; int vtHp; String vHow = "";
	TreeMap<String, int[]> vHit = new TreeMap<>(); static final int[][] VL = { { 0, 11 }, { 0, 12 }, { 0, 13 }, { 0, 14 }, { 0, 15 }, { 1, 12 }, { 1, 13 }, { 1, 14 }, { 1, 15 }, { 1, 11 } }; static final int VSHOTS = 90;
	void lanceGear( Hero h ) throws Exception {
		vg = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.class );
		h.subClass = idx % 2 == 0 ? HeroSubClass.TRUE_ANCESTOR : HeroSubClass.BLOOD_LORD; Talent.initSubclassTalents( h );
		for (LinkedHashMap<Talent, Integer> t : h.talents) for (Talent k : t.keySet()) t.put( k, k.maxPoints() );
		com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood c = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood(); c.identify(); h.belongings.misc = c; c.activate( h );
		Dungeon.quickslot.setSlot( 1, vg ); com.shatteredpixel.shatteredpixeldungeon.items.Item.updateQuickslot();
		if (vg.quickSkill() != com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE) vg.setQuickSkill( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE );
		log( "VL 성배 장착=" + vg.isEquipped( h ) + " 전직=" + h.subClass + " 특성=" + h.talents + " 빠른 사용=" + vg.quickSkill() );
	}
	void lanceReport(){ String r = ""; for (Map.Entry<String, int[]> e : vHit.entrySet()) r += " | " + e.getKey() + " 던짐 " + e.getValue()[0] + " 맞음 " + e.getValue()[1] + " 처치 " + e.getValue()[2]; log( "VL 결과 " + cur() + r ); }
	void lanceStep( Hero h ) throws Exception {
		Level l = Dungeon.level; closeAll();
		if (vt != null){ int[] c = vHit.get( vt.getClass().getSimpleName() ); if (vt.HP < vtHp) c[1]++; if (!vt.isAlive()) c[2]++; vt = null; }
		if (vl == -1 || vn >= VSHOTS || vSince > 60){
			if (vl == -1) lanceGear( h ); vl++; if (vl >= VL.length){ lanceReport(); vl = -1; vn = 0; vSince = 0; vHit.clear(); next(); return; }
			vn = 0; vSince = 0; vReady = false; Dungeon.challenges = (VL[vl][0] == 1 ? Challenges.INVERTED_DUNGEON : 0) | (list.get( idx ).strong ? Challenges.STRONGER_BOSSES : 0); Routes.caves = Routes.Caves.GNOLL_EMPIRE; l.locked = false;
			for (Buff b : h.buffs()) if (b instanceof LockedFloor || b.type == Buff.buffType.NEGATIVE) b.detach();
			to( VL[vl][1], true ); return; }
		if (!vReady){ vReady = true; h.lvl = 12; h.updateHT( true ); Arrays.fill( l.mapped, true ); log( "VL 층 " + (VL[vl][0] == 1 ? "뒤집힌 " : "보통 ") + Dungeon.depth + " " + l.getClass().getSimpleName() + " " + l.width() + "x" + l.height() + " 몹 " + l.mobs.size() );
			if (l instanceof GnollEmpireLevel) for (Class c : new Class[]{ Gnoll.class, GnollExile.class, GnollScout.class, GnollJavelineer.class, ScrapGnoll.class, GnollCenturion.class, GnollGatekeeper.class, Brute.class, ArmoredBrute.class, Shaman.RedShaman.class, Shaman.BlueShaman.class, Shaman.PurpleShaman.class, Bat.class, Spinner.class, Crab.class, WarDrum.class, GnollCage.class }) for (int i = 0; i < 2; i++){ int cell = l.randomRespawnCell( null ); if (cell == -1) continue; Mob m = (Mob) Reflection.newInstance( c ); if (m instanceof GnollCage) ((GnollCage) m).beast = Random.Int( 3 ); m.pos = cell; if (i == 0 && !(m instanceof GnollProp)) ChampionEnemy.rollForChampion( m ); if (Random.Int( 3 ) == 0 && !(m instanceof GnollProp)) m.state = m.SLEEPING; GameScene.add( m ); }
			return; }
		vSince++; h.HP = h.HT; h.buff( Hunger.class ).satisfy( 100 ); vg.fillLife(); for (Buff b : h.buffs()) if (b.type == Buff.buffType.NEGATIVE) b.detach(); if (!h.isAlive()) return;
		if (Random.Int( 5 ) == 0){ h.rest( false ); h.next(); return; }
		//던질 대상: 아직 덜 맞힌 종부터
		Mob best = null; int bn = 0; for (Mob m : l.mobs.toArray( new Mob[0] )){ if (!m.isAlive() || m.sprite == null || m.alignment == Char.Alignment.ALLY) continue; int[] c = vHit.get( m.getClass().getSimpleName() ); int n = (c == null ? 0 : c[0]) * 4 + Random.Int( 6 ); if (best == null || n < bn){ best = m; bn = n; } }
		if (best == null){ if (l instanceof GnollEmpireLevel) for (int i = 0; i < 4; i++) GameScene.add( l.createMob() ); h.rest( false ); h.next(); vSince += 5; return; }
		boolean[] pass = l.passable; ArrayList<Integer> spots = new ArrayList<>(); int range = 1 + Random.Int( 8 );
		for (int i = 0; i < l.length(); i++) if (pass[i] && !l.avoid[i] && Actor.findChar( i ) == null && l.distance( i, best.pos ) <= range && !l.invalidHeroPos( i ) && l.getTransition( i ) == null && new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( i, best.pos, com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica.PROJECTILE ).collisionPos == best.pos) spots.add( i );
		if (!spots.isEmpty() && Random.Int( 6 ) != 0){ h.pos = Random.element( spots ); h.sprite.place( h.pos ); }
		Dungeon.observe(); GameScene.updateFog(); h.checkVisibleMobs(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() );
		vt = best; vtHp = best.HP; String key = best.getClass().getSimpleName(); if (!vHit.containsKey( key )) vHit.put( key, new int[3] ); vHit.get( key )[0]++; vn++; vSince = 0;
		{
			int how = Random.Int( 5 ); com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Vessel ves = h.buff( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Vessel.class );
			vHow = how + " " + key + "@" + best.pos + " 영웅@" + h.pos + " 상태=" + best.state.getClass().getSimpleName(); if (vn <= 3 || vn % 30 == 0) shot( "L" + vl, 3 );
			QuickSlotButton.lastTarget = Random.Int( 3 ) == 0 ? QuickSlotButton.lastTarget : best;
			if (how == 0){ ves.doAction(); if (h.ready) ves.doAction(); if (h.ready) ves.doAction(); }
			else if (how == 1){ vg.use( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE ); GameScene.handleCell( best.pos ); }
			else if (how == 2){ vg.use( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE ); GameScene.handleCell( best.pos ); if (h.ready) ves.doAction(); GameScene.handleCell( best.pos ); }
			else if (how == 3){ vg.use( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE ); int c = h.pos + PathFinder.NEIGHBOURS8[Random.Int( 8 )] * (1 + Random.Int( 3 )); if (c >= 0 && c < l.length()) GameScene.handleCell( c ); }
			else { vg.use( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.LANCE ); GameScene.handleCell( Random.Int( 2 ) == 0 ? Random.Int( l.length() ) : best.pos ); }
		}
	}
	//자객의 상점 기름: 전직 전 → 전직하자 곧 놓임 → 사기(세트에 담김·넘친 것은 가방) → 나갔다 와도 다시 안 놓임 → 예전에 지나온 상점 → 임프로 바뀐 상점 → 상점마다 놓는 자리 → 몹마다 기름·고기
	int zs = 0;
	String flasks(){ int w = Dungeon.level.width(); String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) for (Item i : q.items) if (i instanceof OilFlask) r += " " + i.name() + "x" + i.quantity() + "@" + q.pos % w + "," + q.pos / w + " " + q.type + " " + com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper.sellPrice( i ) + "금"; Mob m = keeper(); return "진행도 " + Dungeon.depth + " " + (m == null ? "상인 없음" : m.getClass().getSimpleName() + "@" + m.pos % w + "," + m.pos / w) + " 기름:" + (r.isEmpty() ? " 없음" : r); }
	com.shatteredpixel.shatteredpixeldungeon.items.Heap flaskHeap( Class c ){ for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) if (q.peek() != null && q.peek().getClass() == c) return q; return null; }
	void firstButton() throws Exception { Field mf = Group.class.getDeclaredField( "members" ); mf.setAccessible( true ); for (Object o : ((ArrayList) mf.get( top() )).toArray()) if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.RedButton){ Method m = o.getClass().getDeclaredMethod( "onClick" ); m.setAccessible( true ); m.invoke( o ); return; } log( "OSH 단추 없음" ); }
	void pass( Hero h ){ h.rest( false ); h.next(); waitUntil += 1200; }
	void oilShopStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 1000; zs++; int k = 0;
		if (zs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (zs == ++k){ h.lvl = 20; h.updateHT( true ); h.HP = h.HT; Dungeon.gold = 5000; stand( h, keeper().pos, 3 ); pass( h ); return; }
		if (zs == ++k){ pass( h ); return; }
		if (zs == ++k){ log( "OSH 전직 전 " + flasks() ); shot( "before", 1 ); h.subClass = HeroSubClass.CUTTHROAT; Talent.initSubclassTalents( h ); OilKit.grant( h ); ok = h.belongings.getItem( OilKit.class ); pass( h ); return; }
		if (zs == ++k){ log( "OSH 전직 뒤 한 턴 " + flasks() ); com.shatteredpixel.shatteredpixeldungeon.items.Heap q = flaskHeap( OilFlask.Animal.class ); if (q != null) com.watabou.noosa.Camera.main.snapTo( q.pos % Dungeon.level.width() * 16 + 8, q.pos / Dungeon.level.width() * 16 + 8 ); return; }
		if (zs == ++k){ shot( "after", 1 ); pass( h ); return; }
		if (zs == ++k){ pass( h ); return; }
		if (zs == ++k){ log( "OSH 더 지나도 " + flasks() ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTradeItem( flaskHeap( OilFlask.Animal.class ) ) ); return; }
		if (zs == ++k){ shot( "buy", 1 ); coinFits( "기름 사기" ); log( "OSH 사기 전 금화 " + Dungeon.gold + " 짐승 " + ok.animal ); firstButton(); waitUntil += 1500; return; }
		if (zs == ++k){ int bag = 0; for (Item i : h.belongings) if (i instanceof OilFlask) bag += i.quantity(); log( "OSH 산 뒤 금화 " + Dungeon.gold + " 짐승 " + ok.animal + " 가방에 남은 병 " + bag + " " + flasks() ); shot( "bought", 1 ); closeAll(); ok.plant = 11; GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTradeItem( flaskHeap( OilFlask.Plant.class ) ) ); return; }
		if (zs == ++k){ shot( "buy", 2 ); firstButton(); waitUntil += 1500; return; }
		if (zs == ++k){ closeAll(); OilFlask f = h.belongings.getItem( OilFlask.Plant.class ); log( "OSH 11/12에서 사면 식물 " + ok.plant + " 가방의 병 " + (f == null ? 0 : f.quantity()) ); if (f != null) f.execute( h, "POUR" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, f ) ); return; }
		if (zs == ++k){ shot( "flask", 1 ); coinFits( "남은 병" ); closeAll(); OilFlask f = h.belongings.getItem( OilFlask.Plant.class ); int a = ok.plant, b = f.quantity(); ok.plant = 11; f.execute( h, "POUR" ); waitUntil += 1200; log( "OSH 가득할 때 담기 " + a + " 병 " + b + " → 한 칸 비우고 담기 " + ok.plant + " 병 " + f.quantity() ); return; }
		if (zs == ++k){ OilFlask f = h.belongings.getItem( OilFlask.Plant.class ); ok.plant = 0; f.execute( h, "POUR" ); log( "OSH 마저 담기 " + ok.plant + " 병이 가방에 있음=" + (h.belongings.getItem( OilFlask.Plant.class ) != null) ); waitUntil += 1200; return; }
		if (zs == ++k){ to( 7, true ); return; }
		if (zs == ++k){ to( 6, false ); return; }
		if (zs == ++k){ stand( h, keeper().pos, 3 ); pass( h ); return; }
		if (zs == ++k){ log( "OSH 다 산 상점에 다시 옴 " + flasks() ); h.subClass = HeroSubClass.NONE; quest( false ); to( 10, true ); return; }
		if (zs == ++k){ stand( h, keeper().pos, 3 ); pass( h ); return; }
		if (zs == ++k){ log( "OSH 전직 전에 지나감 " + flasks() ); to( 9, true ); return; }
		if (zs == ++k){ h.subClass = HeroSubClass.CUTTHROAT; to( 10, false ); return; }
		if (zs == ++k){ stand( h, keeper().pos, 3 ); pass( h ); return; }
		if (zs == ++k){ log( "OSH 전직하고 다시 옴 " + flasks() ); shot( "old", 1 ); to( 9, false ); return; }
		if (zs == ++k){ quest( true ); to( 10, false ); return; }
		if (zs == ++k){ stand( h, keeper().pos, 3 ); pass( h ); return; }
		if (zs == ++k){ log( "OSH 임프로 바뀐 뒤 " + flasks() ); shot( "imp", 1 ); com.watabou.noosa.Camera.main.zoom( 2 ); return; }
		if (zs == ++k){ shot( "imp", 2 );
			//몹마다 400마리: 기름과 고기
			arena( h ); h.lvl = 1; int bad = 0; String yes = "", no = "";
			Class[] mc = { Rat.class, Albino.class, FetidRat.class, Snake.class, Crab.class, HermitCrab.class, GreatCrab.class, Bat.class, CrystalVeinMobs.CrystalBat.class, Spinner.class, BloodSpider.class, CrystalVeinMobs.CrystalSpinner.class, FungalSpinner.class, Piranha.class, PhantomPiranha.class, DragonNestMobs.Wyvern.class, DragonNestMobs.Whelp.class,
				Thief.class, Bandit.class, Guard.class, Ghoul.class, GhoulGnoll.class, Gnoll.class, GnollTrickster.class, GnollExile.class, GnollScout.class, GnollPhalanx.class, GnollCenturion.class, GnollJavelineer.class, GnollGatekeeper.class, GnollGuard.class, GnollSapper.class, Brute.class, ArmoredBrute.class, Shaman.RedShaman.class, Monk.class, Senior.class, Warlock.class, Necromancer.class, Skeleton.class, Succubus.class, DragonNestMobs.DragonPriestess.class, DragonNestMobs.DragonkinHunter.class, VampireBride.class, CastleKnight.class, RipperDemon.class, Scorpio.class, Eye.class, DemonSpawner.class, Swarm.class, Slime.class, CausticSlime.class, Golem.class, DM100.class, DM200.class, Wraith.class, YogDzewa.Larva.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultRat.class, Bee.class, Elemental.FireElemental.class, RotLasher.class };
			for (Class c : mc){ try { int oil = 0, meat = 0; Mob m0 = (Mob) Reflection.newInstance( c ); for (int i = 0; i < 400; i++){ Mob m = (Mob) Reflection.newInstance( c ); m.pos = at( 0, 0 ); ok.animal = 0; OilKit.onKill( m ); oil += ok.animal; com.shatteredpixel.shatteredpixeldungeon.items.Heap q = Dungeon.level.heaps.get( at( 0, 0 ) ); if (q != null){ for (Item it : q.items) if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat) meat += it.quantity(); q.destroy(); } } String t = " " + m0.name() + " " + oil + "/" + meat; if (oil + meat > 0) yes += t; else no += " " + m0.name(); } catch (Throwable e){ bad++; log( "OSH 오류 " + c.getSimpleName() + " " + e ); } }
			log( "OSH 400마리 기름/고기 나옴:" + yes ); log( "OSH 하나도 안 나옴:" + no + " | 오류 " + bad );
			h.lvl = 30; int meat = 0, oil = 0; for (int i = 0; i < 400; i++){ Mob m = new Rat(); m.pos = at( 0, 0 ); ok.animal = 0; OilKit.onKill( m ); oil += ok.animal; com.shatteredpixel.shatteredpixeldungeon.items.Heap q = Dungeon.level.heaps.get( at( 0, 0 ) ); if (q != null){ meat += q.peek().quantity(); q.destroy(); } } log( "OSH 30레벨이 쥐 400마리: 기름 " + oil + " 고기 " + meat );
			//진짜로 쓰러뜨리기: 놀 투척병과 박쥐가 떨어뜨리는 것
			h.lvl = 15; for (Class c : new Class[]{ GnollJavelineer.class, Thief.class, Spinner.class, Rat.class }) for (int cut = 0; cut < 2; cut++){ h.subClass = cut == 1 ? HeroSubClass.CUTTHROAT : HeroSubClass.ASSASSIN; if (c == Rat.class) h.lvl = 5; else h.lvl = 15; TreeMap<String, Integer> got = new TreeMap<>(); int o2 = 0; for (int i = 0; i < 300; i++){ Mob m = (Mob) Reflection.newInstance( c ); m.pos = at( 0, 0 ); GameScene.add( m ); ok.animal = 0; m.die( h ); o2 += ok.animal; if (m.sprite != null) m.sprite.killAndErase(); com.shatteredpixel.shatteredpixeldungeon.items.Heap q = Dungeon.level.heaps.get( at( 0, 0 ) ); if (q != null){ for (Item it : q.items) { String z = it.getClass().getSimpleName(); got.put( z, (got.containsKey( z ) ? got.get( z ) : 0) + (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.Gold ? 1 : it.quantity()) ); } q.destroy(); } } log( "OSH 진짜 처치 300 " + c.getSimpleName() + (cut == 1 ? " 자객" : " 암살자") + " 기름 " + o2 + " " + got ); }
			h.subClass = HeroSubClass.CUTTHROAT; return; }
		if (zs == ++k){ for (Languages lang : new Languages[]{ Languages.ENGLISH, Languages.KOREAN }){ Messages.setup( lang ); String t = ""; for (Item i : new Item[]{ new OilFlask.Animal(), new OilFlask.Plant() }){ i.quantity( 3 ); t += " [" + i.title() + "] " + i.info().replace( '\n', ' ' ) + " (" + i.actionName( "POUR", h ) + ")"; } log( "OSH 문구 " + lang + t + " || " + HeroSubClass.CUTTHROAT.desc().replace( '\n', ' ' ) ); }
			GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.ROGUE, HeroSubClass.CUTTHROAT ) ); return; }
		if (zs == ++k){ shot( "info", 1 ); coinFits( "자객 설명" ); closeAll(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, ok ) ); return; }
		if (zs == ++k){ shot( "kit", 1 ); coinFits( "기름 추출 세트" ); closeAll();
			//상점 층을 여러 번 만들어 놓는 자리를 셈
			int d0 = Dungeon.depth, c0 = Dungeon.challenges, hp = h.pos; Level keep = Dungeon.level; Object lv = Game.scene(); long s0 = Dungeon.seed; scene( null );
			for (int inv = 0; inv < 2; inv++) for (int d : inv == 0 ? new int[]{ 6, 11, 16 } : new int[]{ 6, 10, 15, 20 }){ Dungeon.challenges = inv == 0 ? 0 : Challenges.INVERTED_DUNGEON; int good = 0, n = 0, far = 0, nearK = 0, door = 0, outside = 0; String err = "";
				for (int i = 0; i < 25; i++){ try { Dungeon.seed = 700 + i * 37; Dungeon.depth = d; Dungeon.level = null; h.pos = 0; Level q = Dungeon.newLevel(); Dungeon.level = q; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper sk = null; for (Mob m : q.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper) sk = (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper) m; if (sk == null) continue; n++; HashSet<Integer> sale = new HashSet<>(); for (com.shatteredpixel.shatteredpixeldungeon.items.Heap z : q.heaps.valueList()) if (z.type == com.shatteredpixel.shatteredpixeldungeon.items.Heap.Type.FOR_SALE) sale.add( z.pos ); if (!OilFlask.stock( sk )) continue; good++;
					for (com.shatteredpixel.shatteredpixeldungeon.items.Heap z : q.heaps.valueList()) if (z.peek() instanceof OilFlask){ int nr = 99; for (int x : sale) nr = Math.min( nr, q.distance( x, z.pos ) ); far = Math.max( far, nr ); if (q.adjacent( sk.pos, z.pos )) nearK++; for (int x : PathFinder.NEIGHBOURS4) if (q.map[z.pos + x] == Terrain.DOOR) door++; if (z.size() != 1 || !q.passable[z.pos]) outside++; if (i == 0) err += " " + (z.pos % q.width() - sk.pos % q.width()) + "," + (z.pos / q.width() - sk.pos / q.width()); } }
					catch (Throwable e){ err += " !" + e + " " + e.getStackTrace()[0]; } }
				log( "OSH 만들기 " + (inv == 0 ? "보통 " : "뒤집힌 ") + d + " 상점 " + n + " 놓음 " + good + " 물건에서 가장 먼 거리 " + far + " 상인 곁 " + nearK + " 문 앞 " + door + " 이상한 자리 " + outside + " 상인에서" + err ); }
			Dungeon.seed = s0; Dungeon.depth = d0; Dungeon.challenges = c0; Dungeon.level = keep; h.pos = hp; PathFinder.setMapSize( keep.width(), keep.height() ); scene( lv ); finishAll(); return; }
		finishAll();
	}
	int ss = 0;
	void startStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; ss++; int k = 0; Level l = Dungeon.level; int w = l.width();
		if (ss > 1 && ss < 20) shot( "s" + (ss < 10 ? "0" : "") + ss, 1 );
		if (ss == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (ss == ++k){
			log( "START 층=" + l.getClass().getSimpleName() + " 화면층=" + InvertedDungeon.floor() + " 몹=" + l.mobs.size() + " 물건=" + l.heaps.valueList().size() + " 시야=" + l.viewDistance + " 영웅=" + h.pos % w + "," + h.pos / w + " 들어온 자리=" + l.entrance() % w + "," + l.entrance() / w + " 나갈 계단=" + l.exit() % w + "," + l.exit() / w + " 지형=" + l.map[l.exit()] + " 잠김=" + l.locked + " 다시 나타남=" + (l.addRespawner() != null) );
			for (com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition t : l.transitions) log( "   계단 " + t.type + " → " + t.destDepth + " 칸 " + t.left + "~" + t.right + "," + t.top + "~" + t.bottom );
			com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); return; }
		if (ss == ++k){ h.pos = 16 + 15 * w; h.sprite.place( h.pos ); Dungeon.observe(); h.handle( 16 + 9 * w ); h.next(); waitUntil += 3000; return; }
		if (ss == ++k){ log( "START 막힌 계단 → " + what() + " 영웅=" + h.pos % w + "," + h.pos / w ); closeAll(); h.handle( 16 + 14 * w ); h.next(); waitUntil += 2500; return; }
		if (ss == ++k){ log( "START 이동 뒤 영웅=" + h.pos % w + "," + h.pos / w + " 잠김=" + l.locked + " 몹=" + l.mobs.size() ); com.watabou.noosa.Camera.main.zoom( 2 ); return; }
		if (ss == ++k){ for (int i = 0; i < 30; i++) ; h.handle( l.exit() ); h.next(); waitUntil += 6000; return; }
		if (ss == ++k && Dungeon.depth == 1){ ss--; h.handle( l.exit() ); h.next(); waitUntil += 3000; if (stuck++ > 6){ log( "START 못 올라감" ); ss++; } return; }
		if (ss == k){ int sp = 0; String m = ""; for (Mob q : l.mobs){ if (q instanceof DemonSpawner) sp++; m += " " + q.name() + ":" + q.HT; } log( "START 올라옴 depth=" + Dungeon.depth + " 화면층=" + InvertedDungeon.floor() + " " + l.getClass().getSimpleName() + " 악마소환수=" + sp + " 물건=" + l.heaps.valueList().size() + m ); com.watabou.noosa.Camera.main.zoom( 5 );
			for (Mob q : l.mobs) if (q instanceof DemonSpawner){ for (int c : PathFinder.NEIGHBOURS8) if (l.passable[q.pos + 2 * c] && Actor.findChar( q.pos + 2 * c ) == null){ h.pos = q.pos + 2 * c; h.sprite.place( h.pos ); Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); break; } } return; }
		if (ss == ++k){
			int d0 = Dungeon.depth; Level keep = Dungeon.level; Object live = Game.scene();
			for (int d = 1; d <= 5; d++){ int[] cnt = new int[4]; float items = 0, mobs = 0, food = 0; int n = 40, bad = 0; String err = "";
				for (int i = 0; i < n; i++){ Dungeon.seed = 1000 + i * 77; Dungeon.depth = d; Dungeon.level = null; scene( null ); try { Level q = d == 1 ? new com.shatteredpixel.shatteredpixeldungeon.levels.InvertedStartLevel() : new com.shatteredpixel.shatteredpixeldungeon.levels.HallsLevel(); q.create(); int sp = 0; for (Mob m : q.mobs) if (m instanceof DemonSpawner) sp++; cnt[Math.min( 3, sp )]++; mobs += q.mobs.size() - sp; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : q.heaps.valueList()) for (com.shatteredpixel.shatteredpixeldungeon.items.Item it : hp.items){ items++; if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.food.Food) food++; } }
					catch (Throwable e){ bad++; if (err.isEmpty()) err = e.toString(); System.out.println( "   실패 씨앗 " + Dungeon.seed + " 진행도 " + d + " " + e ); StackTraceElement[] tr = e.getStackTrace(); for (int j = 0; j < Math.min( 9, tr.length ); j++) System.out.println( "      " + tr[j] ); } }
				log( "LEVELS 진행도 " + d + " (화면 " + (26 - d) + "층) " + n + "번: 악마 소환수 없음/1/2/3=" + Arrays.toString( cnt ) + " 몹 " + mobs / n + " 물건 " + items / n + " 음식 " + food / n + " 실패 " + bad + " " + err ); }
			Dungeon.depth = d0; Dungeon.level = keep; PathFinder.setMapSize( keep.width(), keep.height() ); scene( live ); mildStats( h ); finishAll(); return; }
	}
	void mildStats( Hero h ) throws Exception {
		int d0 = Dungeon.depth; Class[] cs = { Succubus.class, Eye.class, Scorpio.class, Acidic.class, RipperDemon.class, DemonSpawner.class, Ghoul.class, Elemental.FireElemental.class, Elemental.FrostElemental.class, Elemental.ShockElemental.class, Elemental.ChaosElemental.class, Warlock.class, Monk.class, Senior.class, Golem.class, DwarfKing.DKGhoul.class, DwarfKing.DKMonk.class };
		for (Class c : cs){ Mob m = (Mob) Reflection.newInstance( c ); int nat = c == Succubus.class || c == Eye.class || c == Scorpio.class || c == Acidic.class || c == RipperDemon.class || c == DemonSpawner.class ? 3 : c.getName().contains( "DK" ) ? 6 : 8; String r = "";
			for (int on = 0; on < 2; on++){ Dungeon.challenges = on == 0 ? 0 : Challenges.INVERTED_DUNGEON; Dungeon.depth = nat; m = (Mob) Reflection.newInstance( c ); m.pos = h.pos; m.sprite = m.sprite(); if (on == 1) InvertedDungeon.onAdd( m );
				r += (on == 0 ? " 원작" : " | 도전") + " 약화=" + InvertedDungeon.mild( m ) + " 체력=" + m.HT; float dm = 0; for (int i = 0; i < 400; i++) dm += m.damageRoll(); r += " 공격=" + Math.round( dm / 40 * AscensionChallenge.statModifier( m ) ) / 10f + " 간격=" + m.attackDelay();
				if (m instanceof Succubus || m instanceof Scorpio || m instanceof Elemental.FireElemental || m instanceof Elemental.FrostElemental){
					int hit = 0; float dur = 0; int HP = h.HP; Class[] bf = { Charm.class, Cripple.class, Burning.class, Chill.class, Ooze.class }; int[] got = new int[5]; float[] len = new float[5];
					for (int i = 0; i < 1500; i++){ for (Class b : bf) if (h.buff( b ) != null) h.buff( b ).detach(); Frost fz = h.buff( Frost.class ); if (fz != null) fz.detach(); m.attackProc( h, 1 ); for (int q = 0; q < 5; q++){ Buff b = h.buff( bf[q] ); if (b != null){ got[q]++; len[q] += b instanceof FlavourBuff ? b.cooldown() : 0; } } h.HP = GOD; }
					for (int q = 0; q < 5; q++) if (got[q] > 0) r += " " + bf[q].getSimpleName() + " " + got[q] / 15 + "% " + Math.round( len[q] / got[q] * 10 ) / 10f + "턴"; for (Class b : bf) if (h.buff( b ) != null) h.buff( b ).detach(); }
			}
			System.out.println( "   능력 " + c.getSimpleName() + r ); }
		Dungeon.depth = d0; Dungeon.challenges = Challenges.INVERTED_DUNGEON;
		Dungeon.depth = 12; Mob a = new Golem(); boolean x = InvertedDungeon.mild( a ); Dungeon.depth = 8; Mob b = TamerPartner.create( Golem.class, 8, 77, null, false, null ); log( "MILD 12층=" + x + " 동료=" + InvertedDungeon.mild( b ) + " 쥐=" + InvertedDungeon.mild( new Rat() ) ); Dungeon.depth = d0;
	}

	//요정 여왕: 대기·이동·공격·고유기·창
	Mob fairy; int fs = 0;
	void fairy( Hero h ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); }
		int w = Dungeon.level.width(), ht = Dungeon.level.height(); ox = Math.max( 7, Math.min( w - 8, h.pos % w ) ); oy = Math.max( 6, Math.min( ht - 7, h.pos / w ) );
		for (int x = -6; x <= 6; x++) for (int y = -5; y <= 5; y++) Level.set( at( x, y ), Math.abs( x ) == 6 || Math.abs( y ) == 5 ? Terrain.WALL : y > 2 && x < -2 ? Terrain.WATER : Terrain.EMPTY );
		h.pos = at( 0, 0 ); h.sprite.place( h.pos ); Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); Dungeon.observe(); GameScene.updateFog();
		h.lvl = 28; h.belongings.weapon = new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome(); vaultCap = com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get();
		fairy = summonOf( SummonMob.FairyQueen.class, 20, 4, 3, 1 ); fairy.pos = at( -2, 0 ); GameScene.add( fairy ); Mob b = summonOf( SummonMob.Lunaris.class, 20, 5, 2, 2 ); b.pos = at( 2, -2 ); b.state = b.PASSIVE; GameScene.add( b ); Mob c = summonOf( SummonMob.Mermaid.class, 20, 4, 2, 3 ); c.pos = at( 3, 1 ); c.state = c.PASSIVE; GameScene.add( c );
		com.watabou.noosa.Camera.main.zoom( 6 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() );
	}
	void fairyStep( Hero h ) throws Exception {
		fs++; waitUntil = System.currentTimeMillis() + 700;
		if (fs == 1) return;
		if (fs == 2){ film( "idle", 10 ); waitUntil += 1500; return; }
		if (fs == 3){ log( "FAIRY 몸 " + fairy.sprite.bodyWidth() + "x" + fairy.sprite.bodyHeight() + " 배율 " + fairy.sprite.scale.x ); dummy = new Rat(); dummy.HT = dummy.HP = 4000; dummy.pos = at( -5, -3 ); GameScene.add( dummy ); film( "hit", 40 ); h.rest( false ); h.next(); return; }
		if (fs <= 11){ h.rest( false ); h.next(); return; }
		if (fs == 12){ live = 0; dummy.die( null ); open( vaultCap, fairy ); waitUntil += 500; return; }
		if (fs == 13){ shot( "wnd", 1 ); closeAll(); GameScene.show( com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.open( vaultCap ) ); return; }
		if (fs == 14){ shot( "book", 1 ); closeAll(); log( "FAIRY 적 체력 " + dummy.HP ); next(); return; }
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
		if (More.step( this, s, h )) return;
		if (s.kind.equals( "book" )){ bookStep( h ); return; }
		if (s.kind.equals( "start" )){ startStep( h ); return; }
		if (s.kind.equals( "shop" )){ shopStep( h ); return; }
		if (s.kind.equals( "coin" )){ coinStep( h ); return; }
		if (s.kind.equals( "msub" )){ msubStep( h ); return; }
		if (s.kind.equals( "thrower" )){ throwStep( h ); return; }
		if (s.kind.equals( "bows" )){ bowStep( h ); return; }
		if (s.kind.equals( "bowfx" )){ bowFxStep( h ); return; }
		if (s.kind.equals( "bow3" )){ bow3Step( h ); return; }
		if (s.kind.equals( "glad" )){ gladStep( h ); return; }
		if (s.kind.equals( "craft" )){ craftStep( h ); return; }
		if (s.kind.equals( "devbow" )){ devBowStep( h ); return; }
		if (s.kind.equals( "arms" )){ armsStep( h ); return; }
		if (s.kind.equals( "synth" )){ synthStep( h ); return; }
		if (s.kind.equals( "relic" )){ relicStep( h ); return; }
		if (s.kind.equals( "wands" )){ wandsStep( h ); return; }
		if (s.kind.equals( "oil" )){ oilStep( h ); return; }
		if (s.kind.equals( "oilshop" )){ oilShopStep( h ); return; }
		if (s.kind.equals( "vlance" )){ lanceStep( h ); return; }
		if (s.kind.equals( "vmonkey" )){ monkeyStep( h ); return; }
		if (s.kind.equals( "vedge" )){ edgeStep( h ); return; }
		if (s.kind.equals( "robe" )){ robeStep( h ); return; }
		if (s.kind.equals( "knightpx" )){ knightPxStep( h ); return; }
		if (s.kind.equals( "text" )){ textStep( h ); return; }
		if (s.kind.equals( "joseon" )){ joseonStep( h ); return; }
		if (s.kind.equals( "magus" )){ magusStep( h ); return; }
		if (s.kind.equals( "dev" )){ devStep( h ); return; }
		if (s.kind.equals( "key" )){ keyStep( h ); return; }
		if (s.kind.equals( "release" )){ relOn = true; Dungeon.saveAll(); SPDSettings.devTools( false ); fakeCrash(); spAt = System.currentTimeMillis() + 3000; ShatteredPixelDungeon.switchNoFade( TitleScene.class ); return; }
		if (s.kind.equals( "anotherui" )){ auiOn = true; Dungeon.saveAll(); spAt = System.currentTimeMillis() + 3000; GamesInProgress.selectedClass = null; AnotherMode.selected = true; ShatteredPixelDungeon.switchNoFade( com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class ); return; }
		if (s.kind.equals( "splash" )){ Dungeon.saveAll(); spAt = System.currentTimeMillis() + 3000; GamesInProgress.selectedClass = HeroClass.WARRIOR; ShatteredPixelDungeon.switchNoFade( com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class ); return; }
		if (s.kind.equals( "lag" )){ lagStep( h ); return; }
		if (s.kind.equals( "powers" )){ powersStep( h ); return; }
		if (s.kind.equals( "omens" )){ omensStep( h ); return; }
		if (s.kind.equals( "lantern" )){ lanternStep( h ); return; }
		if (s.kind.equals( "evo" )){ evoStep( h ); return; }
		if (s.kind.equals( "market" )){ marketStep( h ); return; }
		if (s.kind.equals( "foods" )){ foodsStep( h ); return; }
		if (s.kind.equals( "frag" )){ fragStep( h, s ); return; }
		if (s.kind.equals( "rift" )){ riftStep( h ); return; }
		if (s.kind.equals( "arts4" )){ if (AnotherMode.isSummoner( h )) summonArtsStep( h ); else tamerArtsStep( h ); return; }
		if (s.kind.equals( "knight" )){ knightStep( h ); return; }
		if (s.kind.equals( "twin" )){ twinStep( h ); return; }
		if (s.kind.equals( "mageelem" )){ elemStep( h ); return; }
		if (s.kind.equals( "city" ) && cityStep( h )) return;
		if (s.kind.equals( "champ" ) && champStep( h, s )) return;
		if (s.kind.equals( "dark" ) && darkStep( h, s )) return;
		if (s.kind.equals( "friend" ) && friendStep( h, s )) return;
		if (s.kind.equals( "aims" ) && aimsStep( h, s )) return;
		if (s.kind.equals( "volt" ) && voltStep( h, s )) return;
		if (s.kind.equals( "surf" )){ surfI = 0; surfaceAt = 0; h.belongings.backpack.items.clear(); com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.setFriend( PALS[0] ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil = System.currentTimeMillis() + 4000; Game.switchScene( com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene.class ); return; }
		if (s.kind.equals( "trick" ) && trickStep( h, s )) return;
		if (s.kind.equals( "water" )){ waterStep( h ); return; }
		if (s.kind.equals( "stars" )){ starsStep( h ); return; }
		if (s.kind.equals( "manapot" )){ manaPotStep( h ); return; }
		if (s.kind.equals( "boss" ) && Dungeon.depth != s.p){ log( "UP " + s.name + " → 진행도 " + Dungeon.depth + " " + l.getClass().getSimpleName() + " 시도=" + upStage ); next(); return; }
		if (s.kind.equals( "boss" ) && turns == 1){ room( l, h.pos, s.name ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); shot( "in", 1 ); }
		if (s.kind.equals( "fairy" )){ fairyStep( h ); return; }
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
		if (s.kind.equals( "boss" ) && won){
			if (upStage == 0){ log( "WIN " + s.name ); shot( "win", 1 ); room( l, h.pos, "이긴 뒤" ); }
			System.out.println( "   올라가는 중 " + h.pos % l.width() + "," + h.pos / l.width() + " 켜진 효과=" + h.buffs().size() );
			Arrays.fill( l.mapped, true );
			if (upStage++ > 20 || turns > 900){ log( "NOT UP " + s.name ); next(); return; }
			if (l.distance( h.pos, l.exit() ) <= 3) shot( "up", 1 );
			for (Mob m : l.mobs.toArray( new Mob[0] )) if (m.alignment == Char.Alignment.ENEMY) m.destroy();
			waitUntil = System.currentTimeMillis() + 1500; h.handle( l.exit() ); h.next(); return; }
		if (turns > (s.kind.matches( "gift|early" ) ? 160 : s.kind.equals( "trick" ) ? 6000 : s.kind.matches( "champ|friend" ) ? 1200 : 600)){ log( s.kind.matches( "gift|early" ) ? "done" : "NOT FINISHED " + s.name ); shot( "end", 1 ); next(); return; }

		if (s.kind.equals( "aims" )){ aimsShoot( h, s ); return; }
		if (s.kind.equals( "volt" )){ voltCast( h, s ); return; }
		if (s.kind.matches( "city|champ|dark|trick|friend" )){ int to = flee( h ); if (to == -2){ trapped++; log( "TRAPPED 왕도 t" + turns + " 속박=" + (h.buff( Roots.class ) != null) + " 마비=" + h.paralysed + " 체력 " + h.HP + strikesOf( h ) ); shot( "trapped", 3 ); } else if (to == -3){ h.rest( false ); return; } else if (to != -1){ if (Actor.findChar( to ) == null) dodges++; go( h, to ); return; } }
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
	//렉 재기(lag): 마도사의 모든 마법을 두 번씩 쓰며 프레임마다 걸린 시간·그림 수·그래픽 버퍼 수를 잼. 25층은 요그제바를 깨워 놓고. 끝에 전직 정보 창의 i 단추도 눌러 봄
	//한 프레임이 9ms를 넘기면 그때 무엇을 하고 있었는지 2ms마다 적음
	volatile long lagFrom = 0; volatile String lagName = "";
	void lagWatch(){ final Thread main = Thread.currentThread(); Thread w = new Thread(){ @Override public void run(){ while (true){ try { Thread.sleep( 2 ); } catch (InterruptedException e){ return; } long f = lagFrom; if (!lagOn || f == 0 || System.nanoTime() - f < 9e6) continue; StringBuilder b = new StringBuilder(); int n = 0; for (StackTraceElement e : main.getStackTrace()){ if (n++ > 16) break; b.append( " < " ).append( e.getClassName().substring( e.getClassName().lastIndexOf( '.' ) + 1 ) ).append( '.' ).append( e.getMethodName() ).append( ':' ).append( e.getLineNumber() ); } log( "STALL " + lagName + " " + (System.nanoTime() - f) / 1000000 + "ms" + b ); } } }; w.setDaemon( true ); w.start(); }
	com.badlogic.gdx.graphics.profiling.GLProfiler lagGl; ArrayList<Float> lagDraw = new ArrayList<>(), lagCall = new ArrayList<>(); boolean lagOn = false; long lagPrev = 0, lagGc = 0; ArrayList<Float> lagCpu = new ArrayList<>(), lagWhole = new ArrayList<>(); int ls = 0, li = 0, lj = 0, lb = 0;
	static float top( ArrayList<Float> a, float q ){ if (a.isEmpty()) return 0; ArrayList<Float> b = new ArrayList<>( a ); Collections.sort( b ); return b.get( Math.min( b.size() - 1, (int) (b.size() * q) ) ); }
	static float mean( ArrayList<Float> a ){ float s = 0; for (float x : a) s += x; return a.isEmpty() ? 0 : s / a.size(); }
	int buffers() throws Exception { Field f = com.watabou.glwrap.Vertexbuffer.class.getDeclaredField( "buffers" ); f.setAccessible( true ); return ((ArrayList) f.get( null )).size(); }
	int textures() throws Exception { Field f = com.watabou.gltextures.TextureCache.class.getDeclaredField( "all" ); f.setAccessible( true ); return ((java.util.Map) f.get( null )).size(); }
	static long gc(){ long n = 0; for (java.lang.management.GarbageCollectorMXBean b : java.lang.management.ManagementFactory.getGarbageCollectorMXBeans()) n += b.getCollectionTime(); return n; }
	void lagStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 300; lastReal = System.currentTimeMillis(); ls++; int k = 0; h.HT = h.HP = 340; Mana m = Mana.of( h ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell[] sp = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.values();
		for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE) b.detach();
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (ls == ++k){ lagGl = new com.badlogic.gdx.graphics.profiling.GLProfiler( Gdx.graphics ); lagGl.enable(); lagWatch(); Gdx.graphics.setVSync( false ); Gdx.graphics.setForegroundFPS( 0 ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (ls == ++k){ h.lvl = 30; h.updateHT( true ); tome( h, 10 ); bosses( m, 5 ); if (Dungeon.depth == 25){ Dungeon.level.occupyCell( h ); h.pos = Dungeon.level.exit() + Dungeon.level.width() * 7; h.sprite.place( h.pos ); Dungeon.level.occupyCell( h ); Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); } else arena( h ); waitUntil += 2500; return; }
		if (ls == ++k){ log( "LAG 층 " + Dungeon.depth + " 몹 " + Dungeon.level.mobs.size() + " " + Dungeon.level.mobs ); shot( "lag", 1 ); return; }
		if (li < sp.length){ ls = k; com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell s = sp[li];
			if (lj % 2 == 0){ closeAll(); HeroSubClass want = s.school == null ? HeroSubClass.NONE : s.school.sub; if (h.subClass != want){ sch( h, want ); com.shatteredpixel.shatteredpixeldungeon.effects.MageFX.preload( s.school ); waitUntil += 1500; return; } m.fill(); m.blinkCd = 0; int goal;
				if (Dungeon.depth == 25){ Mob t = null; for (Mob q : Dungeon.level.mobs) if (q.isAlive() && q.alignment == Char.Alignment.ENEMY && (t == null || Dungeon.level.distance( q.pos, h.pos ) < Dungeon.level.distance( t.pos, h.pos ))) t = q; for (Mob q : Dungeon.level.mobs) q.HP = q.HT; goal = t == null ? h.pos - Dungeon.level.width() * 2 : t.pos; }
				else { foes( h, 1, true, 4000 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); int[][] P = { { 0, 1 }, { 1, 1 }, { -1, 2 } }; for (int i = 0; i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } Dungeon.observe(); goal = am[0].pos; }
				lb = buffers(); lagCpu.clear(); lagWhole.clear(); lagDraw.clear(); lagCall.clear(); lagGc = gc(); lagName = s.name() + (lj / 2 + 1); lagOn = true; lagPrev = 0;
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, s );
				if (s.aim != com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.SELF){ if (s.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.EMPTY){ for (int n : PathFinder.NEIGHBOURS8) if (Dungeon.level.passable[h.pos + n] && Actor.findChar( h.pos + n ) == null){ goal = h.pos + n; break; } } GameScene.handleCell( goal ); }
				lj++; waitUntil += 1700; return; }
			lagOn = false; log( String.format( "LAG %-14s %d번째 화면 평균 %.1f 95%% %.1f 최대 %.1f | 계산 평균 %.1f 95%% %.1f 최대 %.1f | 그리기 평균 %.0f 최대 %.0f 호출 %.0f | %d장 버퍼 +%d (모두 %d) 텍스처 %d GC %dms", s.name(), lj / 2 + 1, mean( lagWhole ), top( lagWhole, 0.95f ), top( lagWhole, 1f ), mean( lagCpu ), top( lagCpu, 0.95f ), top( lagCpu, 1f ), mean( lagDraw ), top( lagDraw, 1f ), mean( lagCall ), lagWhole.size(), buffers() - lb, buffers(), textures(), gc() - lagGc ) );
			if (++lj == 4){ lj = 0; li++; } return; }
		//전직 정보 창
		if (ls == ++k){ di = 0; h.subClass = HeroSubClass.NONE; return; }
		if (di < 9){ ls = k; if (di > 0){ log( "INFO " + di + "번째 i → 맨 위 창 " + top().getClass().getSimpleName() ); snap( "info" + di ); } if (di == 8){ di++; pages( h, HeroClass.MAGE, "ability", 3 ); waitUntil += 700; return; }
			pages( h, HeroClass.MAGE, "info", 2 ); Field f = com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo.class.getDeclaredField( "subScroll" ); f.setAccessible( true ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane p = (com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane) f.get( top() ); f = p.content().getClass().getDeclaredField( "subClsInfos" ); f.setAccessible( true ); com.watabou.noosa.ui.Component b = ((com.watabou.noosa.ui.Component[]) f.get( p.content() ))[di];
			//진짜 손가락처럼: 화면 좌표로 눌렀다 뗌
			p.scrollTo( 0, Math.max( 0, b.centerY() - p.height() / 2 ) ); com.watabou.utils.Point q = p.content().camera().cameraToScreen( b.centerX(), b.centerY() );
			com.watabou.input.PointerEvent.addPointerEvent( new com.watabou.input.PointerEvent( q.x, q.y, 0, com.watabou.input.PointerEvent.Type.DOWN ) ); com.watabou.input.PointerEvent.addPointerEvent( new com.watabou.input.PointerEvent( q.x, q.y, 0, com.watabou.input.PointerEvent.Type.UP ) );
			di++; waitUntil += 700; return; }
		if (ls == ++k){ snap( "ability_tab" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndChooseAbility( new com.shatteredpixel.shatteredpixeldungeon.items.KingsCrown(), h.belongings.armor, h ) ); waitUntil += 700; return; }
		if (ls == ++k){ snap( "ability_crown" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoArmorAbility( HeroClass.MAGE, HeroClass.MAGE.armorAbilities()[0] ) ); waitUntil += 700; return; }
		if (ls == ++k){ snap( "ability_info" ); h.armorAbility = HeroClass.MAGE.armorAbilities()[0]; Talent.initArmorTalents( h ); com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor ca = com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor.upgrade( h, h.belongings.armor ); h.belongings.armor = ca; ca.activate( h ); ca.charge = 100; m.fill(); m.drain( m.current() ); float c0 = ca.charge; h.armorAbility.use( ca, h ); log( "LAG 마력 해방: 마나 0 → " + m.current() + "/" + m.max() + " 충전 " + c0 + " → " + ca.charge + " 버프 " + (h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease.Released.class ) != null) );
			h.armorAbility = new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.mage.WarpBeacon(); Bundle b = new Bundle(); h.storeInBundle( b ); Hero o = new Hero(); o.restoreFromBundle( b ); log( "LAG 예전 저장의 차원문 → " + o.armorAbility.getClass().getSimpleName() + " 4단계 특성 " + o.talents.get( 3 ).keySet() ); h.armorAbility = HeroClass.MAGE.armorAbilities()[0]; waitUntil += 500; return; }
		if (ls == ++k){ shot( "ability_use", 1 ); return; }
		next();
	}
	//10층 보스 방 열쇠(key): 바닥의 열쇠를 줍고 실제로 잠긴 문을 열어 봄. 그 전에 예전 저장(열쇠 층 번호 10)을 흉내 내 불러오면 고쳐지는지도 봄
	int ks = 0; int kDoor = -1, kCell = -1;
	int keys( int d ){ return com.shatteredpixel.shatteredpixeldungeon.journal.Notes.keyCount( new com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey( d ) ); }
	String heapKeys( Level l ){ String q = ""; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : l.heaps.valueList()) for (Item i : hp.items) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey) q += " " + ((com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey) i).depth; return q; }
	void keyStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 600; lastReal = System.currentTimeMillis(); ks++; h.HP = h.HT; Level l = Dungeon.level;
		if (ks == 1){
			for (com.shatteredpixel.shatteredpixeldungeon.items.Heap hp : l.heaps.valueList()) if (hp.peek() instanceof com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey) kCell = hp.pos;
			for (int i = 0; i < l.length(); i++) if (l.map[i] == Terrain.LOCKED_DOOR) kDoor = i;
			log( "KEY 진행도 " + Dungeon.depth + " 화면 " + InvertedDungeon.floor() + "층 뒤집힘=" + l.reversed + " 바닥 열쇠의 층:" + heapKeys( l ) + " 문 " + kDoor );
			//예전 저장: 바닥에 있을 때
			com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey k = (com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey) l.heaps.get( kCell ).peek(); k.depth = 10;
			Bundle b = new Bundle(); b.put( "l", l ); Level o = (Level) b.get( "l" ); log( "KEY 예전 저장(바닥) 불러온 뒤:" + heapKeys( o ) );
			//예전 저장: 이미 주웠을 때
			com.shatteredpixel.shatteredpixeldungeon.items.Heap hp = l.heaps.get( kCell ); l.heaps.remove( kCell ); com.shatteredpixel.shatteredpixeldungeon.journal.Notes.add( new com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey( 10 ) );
			b = new Bundle(); b.put( "l", l ); o = (Level) b.get( "l" ); log( "KEY 예전 저장(주움) 불러온 뒤: 10층 열쇠 " + keys( 10 ) + "개, 이 층 열쇠 " + keys( Dungeon.depth ) + "개" );
			com.shatteredpixel.shatteredpixeldungeon.journal.Notes.remove( new com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey( Dungeon.depth ) ); k.depth = Dungeon.depth; l.heaps.put( kCell, hp );
			h.pos = kCell; h.sprite.place( kCell ); Dungeon.observe(); GameScene.updateFog(); return; }
		if (ks == 2){ h.handle( kCell ); h.next(); return; }
		if (ks == 3){ log( "KEY 주운 뒤 이 층 열쇠 " + keys( Dungeon.depth ) + "개" ); h.pos = kDoor - l.width(); if (!l.passable[h.pos]) h.pos = kDoor + l.width(); h.sprite.place( h.pos ); Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); shot( "door", 1 ); return; }
		if (ks == 4){ h.handle( kDoor ); h.next(); waitUntil += 1500; return; }
		log( "KEY 문을 연 뒤 칸=" + l.map[kDoor] + " 잠김=" + (l.map[kDoor] == Terrain.LOCKED_DOOR) + " 남은 열쇠 " + keys( Dungeon.depth ) + "개" ); shot( "door", 2 ); next();
	}
	//테스터 도구(dev): 소환 창의 모든 분류, 전직 변경 창으로 모든 영웅의 전직을 차례로 바꿔 보기, 보스 목록의 보스마다 실제로 이동
	int ds = 0, di = 0, dj = 0, db = 0, dbad = 0; boolean dan = false, dwait = false;
	String tier3( Hero h ){ int n = 0; for (int v : h.talents.get( 2 ).values()) n += v; return h.talents.get( 2 ).size() + "개/" + n + "점"; }
	void click( Window w, int i ) throws Exception { Field lf = null; for (Field f : com.watabou.noosa.Group.class.getDeclaredFields()) if (f.getName().equals( "members" )) lf = f; lf.setAccessible( true );
		for (Object o : new ArrayList( (ArrayList) lf.get( w ) )) if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane){ Field f = com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane.class.getDeclaredField( "items" ); f.setAccessible( true ); com.watabou.noosa.ui.Component c = (com.watabou.noosa.ui.Component) ((ArrayList) f.get( o )).get( i ); ((com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane) o).onClick( c.left() + 25, c.top() + 8 ); return; } }
	void devStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 250; lastReal = System.currentTimeMillis(); ds++; int k = 0;
		h.HT = h.HP = GOD; if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		DevRemote rem = h.belongings.getItem( DevRemote.class ); int G = DevSummoner.groupCount();
		if (ds == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } waitUntil += 1500; return; }
		if (ds <= k + G){ Field f = com.shatteredpixel.shatteredpixeldungeon.windows.WndDevSummon.class.getDeclaredField( "lastGroup" ); f.setAccessible( true ); f.setInt( null, ds - k - 1 ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndDevSummon( h.belongings.getItem( DevSummoner.class ) ) ); if (ds == k + G) waitUntil += 1500; return; } k += G;
		if (ds == ++k){ shot( "boss", 1 ); for (int i = 0; i < DevSummoner.BOSSES.length; i++) log( "DEV 보스 " + DevSummoner.bossLabel( i ) + " 표시 층=" + DevSummoner.bossDepth( DevSummoner.BOSSES[i] ) ); show( new WndUseItem( null, rem ) ); waitUntil += 1200; return; }
		if (ds == ++k){ shot( "remote", 1 ); di = dj = 0; dan = false; return; }
		//전직 변경
		if (di < HeroClass.values().length){
			ds = k; HeroClass c = HeroClass.values()[di];
			if (dj == 0){ closeAll(); if (h.subClass != HeroSubClass.NONE) log( "DEV 문제: 전직이 남음 " + h.subClass ); h.heroClass = c; h.another = dan; h.talents.clear(); h.metamorphedTalents.clear(); Talent.initClassTalents( h );
				if (AnotherMode.isMagus( h )) Buff.affect( h, Mana.class ); if (AnotherMode.isKnight( h )) Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship.class ); if (AnotherMode.isMaster( h )) Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips.class );
				show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndDevSubclass( rem, h ) ); dj = 1; waitUntil += 700; return; }
			ArrayList<HeroSubClass> cs = com.shatteredpixel.shatteredpixeldungeon.actors.hero.DevSubclass.choices( h );
			if (dj == 1){ shot( "sub_" + c + (dan ? "_another" : ""), 1 ); }
			if (dj <= cs.size()){
				HeroSubClass from = h.subClass, to = cs.get( dj - 1 ); all( h, 1 );
				if (from == HeroSubClass.CHAMPION) h.belongings.secondWep = (KindOfWeapon) new Dagger().identify();
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlyingClay fc = h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlyingClay.class ); if (fc != null){ Field f = fc.getClass().getDeclaredField( "clay" ); f.setAccessible( true ); f.set( fc, new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay() ); f = fc.getClass().getDeclaredField( "depth" ); f.setAccessible( true ); f.setInt( fc, Dungeon.depth ); }
				if (AnotherMode.isMagus( h ) && from != HeroSubClass.NONE) for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell x : com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.values()) if (x.school != null && x.owned( h ) && Mana.of( h ).quick() != x){ Mana.of( h ).setQuick( x ); break; }
				Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndDevSubclass( rem, h ); show( w ); click( w, dj - 1 );
				ArrayList<LinkedHashMap<Talent, Integer>> want = new ArrayList<>(); if (to != HeroSubClass.NONE) Talent.initSubclassTalents( to, want ); int subPts = 0, miss = 0; if (want.size() > 2) for (Talent t : want.get( 2 ).keySet()){ Integer v = h.talents.get( 2 ).get( t ); if (v == null) miss++; else subPts += v; }
				String bf = ""; for (Buff b : h.buffs()) bf += " " + b.getClass().getSimpleName(); boolean ok = h.subClass == to && miss == 0 && subPts == 0 && h.belongings.secondWep == null; if (!ok) dbad++;
				log( "DEV " + c + (dan ? "(어나더)" : "") + " " + from + " → " + h.subClass + (ok ? "" : " 문제!") + " 3단계 " + tier3( h ) + " 버튼=" + (ActionIndicator.action == null ? "없음" : ActionIndicator.action.getClass().getSimpleName()) + (AnotherMode.isMagus( h ) ? " 빠른 마법=" + Mana.of( h ).quick() : "") + " 단검=" + (h.belongings.getItem( Dagger.class ) != null) + " 점토=" + h.belongings.getAllItems( com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay.class ).size() + " 칩 케이스=" + (h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.ChipCase.class ) != null) + " 기름=" + (h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.OilKit.class ) != null) + " 버프" + bf );
				h.spendAndNext( 1f ); dj++; return; }
			//다음 영웅 (어나더가 있으면 어나더도)
			for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof ActionIndicator.Action) b.detach();
			dj = 0; if (!dan && AnotherMode.supported( c )) dan = true; else { dan = false; di++; } return;
		}
		if (ds == ++k){ log( "DEV 전직 변경 끝, 문제 " + dbad ); h.heroClass = HeroClass.WARRIOR; h.another = false; h.talents.clear(); Talent.initClassTalents( h ); h.sprite.showStatus( CharSprite.POSITIVE, " " ); closeAll(); db = 0; dwait = false; return; }
		//보스마다 실제로 이동
		if (dwait){ dwait = false; String who = ""; for (Mob m : Dungeon.level.mobs) if (Char.hasProp( m, Char.Property.BOSS )) who += " " + m.getClass().getSimpleName(); if (Dungeon.level instanceof PrisonBossLevel){ Field f = PrisonBossLevel.class.getDeclaredField( "tengu" ); f.setAccessible( true ); who += " (숨음)" + f.get( Dungeon.level ).getClass().getSimpleName(); }
			log( "DEV 보스 이동 " + DevSummoner.BOSSES[db - 1].getSimpleName() + " → 진행도 " + Dungeon.depth + " 화면 " + InvertedDungeon.floor() + "층 가지 " + Dungeon.branch + " " + Dungeon.level.getClass().getSimpleName() + " 보스:" + who ); if (db == 2 || db == 3) shot( "travel", 3 ); }
		ds = k; if (db >= DevSummoner.BOSSES.length){ next(); return; }
		if (Dungeon.level != null) Dungeon.level.locked = false; Routes.caves = null; dwait = true; if (DevSummoner.bossAbsent( DevSummoner.BOSSES[db] )) dwait = false; DevSummoner.boss( db ); if (!dwait) log( "DEV 보스 없음 표시 " + DevSummoner.bossLabel( db ) + " 층 그대로=" + Dungeon.depth ); db++; waitUntil += 2500;
	}
	//어나더 마도사(magus)·기사단장(knight): 시작 장비, 마법 스물여덟, 학파 고르기, 마나 바, 창 / 완전한 인장, 자세·튕기기, 검술 열둘, 버티기, 창. 이름이 n으로 시작하면 뒤집힌 던전이 아닌 보통 던전
	static final int GI0 = 0;                  //마법 확인을 몇 번째부터 할지 (0이면 처음부터)
	void bosses( Mana m, int n ) throws Exception { Field f = Mana.class.getDeclaredField( "bosses" ); f.setAccessible( true ); f.set( m, n ); }
	int gs = 0, gi = 0; static final HeroSubClass[] SCH = { HeroSubClass.FIRE_SCHOOL, HeroSubClass.ICE_SCHOOL, HeroSubClass.STORM_SCHOOL, HeroSubClass.EARTH_SCHOOL, HeroSubClass.STEEL_SCHOOL, HeroSubClass.WIND_SCHOOL, HeroSubClass.STAR_SCHOOL, HeroSubClass.ECLIPSE_SCHOOL, HeroSubClass.WATER_SCHOOL };
	static final HeroSubClass[] STY = { HeroSubClass.NONE, HeroSubClass.SOUTH_SWIFT, HeroSubClass.EAST_IAI, HeroSubClass.ROYAL_GUARD, HeroSubClass.TWIN_BLADES, HeroSubClass.HEAVY_BLADE };
	int[] hp0; int mana0;
	void sch( Hero h, HeroSubClass s ){ h.subClass = s; if (h.talents.size() > 2) for (Talent t : h.talents.get( 2 ).keySet().toArray( new Talent[0] )) h.talents.get( 2 ).remove( t ); Talent.initClassTalents( h ); if (s != HeroSubClass.NONE) Talent.initSubclassTalents( h ); }
	void all( Hero h, int p ){ for (LinkedHashMap<Talent, Integer> t : h.talents) for (Talent k : t.keySet()) t.put( k, Math.min( p, k.maxPoints() ) ); }
	String talents( Hero h ){ String r = ""; for (LinkedHashMap<Talent, Integer> t : h.talents) r += t.keySet(); return r; }
	com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome tome( Hero h, int lvl ){ com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome t = com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome.held( h ); t.level( lvl ); return t; }
	void show( Window w ) throws Exception { closeAll(); GameScene.show( w ); }
	void pages( Hero h, HeroClass c, String tag, int tab ) throws Exception { Field gf = Badges.class.getDeclaredField( "global" ); gf.setAccessible( true ); Collections.addAll( (HashSet<Badges.Badge>) gf.get( null ), Badges.Badge.BOSS_SLAIN_2, Badges.Badge.BOSS_SLAIN_4 ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo( c ); show( w ); ((com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed) w).select( tab ); }
	//영웅 선택 화면의 어나더 단추: 영웅 버튼이 모두 함께 바뀌는지 (세로 → 가로)
	//출시판의 숨긴 것들 (n03_release, 12-30): 실험 모드 버튼·튕김 기록 창이 안 보이다가, 연결 설정에서 켜면 다시 나오는지 (세로·가로)
	boolean relOn = false; int rel = 0;
	void fakeCrash(){ Gdx.files.local( "mod_crash_log.txt" ).writeString( "v0 / test\njava.lang.RuntimeException: 점검용\n\tat com.shatteredpixel.shatteredpixeldungeon.Test.run(Test.java:1)", false, "UTF-8" ); }
	static void words( Group g, StringBuilder b, String want, ArrayList<Object> hit ) throws Exception { Field f = Group.class.getDeclaredField( "members" ); f.setAccessible( true ); for (Object o : new ArrayList<Object>( (ArrayList) f.get( g ) )){ if (o == null || !((com.watabou.noosa.Gizmo) o).exists) continue; String t = null; if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton) t = ((com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton) o).text(); if (t != null){ b.append( " [" + t + "]" ); if (want != null && t.contains( want )) hit.add( o ); } if (o instanceof Group) words( (Group) o, b, want, hit ); } }
	boolean optionsHave( String t ) throws Exception { StringBuilder b = new StringBuilder(); ArrayList<Object> hit = new ArrayList<>(); words( (Group) hsField( "optionsPane" ), b, t, hit ); log( "REL 영웅 선택 단추:" + b ); return !hit.isEmpty(); }
	void relStep() throws Exception {
		spAt = System.currentTimeMillis() + 1800; lastReal = System.currentTimeMillis(); int k = 0; boolean land = rel >= 100; String z = land ? "land" : "port"; int q = land ? rel - 100 : rel; Class HS = com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class;
		if (q == k++){ check( Game.scene() instanceof TitleScene && anyWindow() == null, z + " 숨긴 채로는 튕김 기록 창이 뜨지 않음" ); shot( z + "_title", 1 ); com.shatteredpixel.shatteredpixeldungeon.windows.WndSettings.last_index = 3; Game.scene().addToFront( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSettings() ); }
		else if (q == k++){ shot( z + "_data_off", 1 ); ArrayList<Object> hit = new ArrayList<>(); words( anyWindow(), new StringBuilder(), com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class, "experiment" ), hit ); check( hit.size() == 1, z + " 연결 설정에 켜는 단추 " + hit.size() ); if (hit.size() > 0) press( hit.get( 0 ) ); check( SPDSettings.devTools() && !SPDSettings.experiment(), "켜면 버튼만 나오고 실험 모드는 꺼진 채" ); }
		else if (q == k++){ shot( z + "_data_on", 1 ); anyWindow().hide(); ShatteredPixelDungeon.switchNoFade( TitleScene.class ); }
		else if (q == k++){ check( anyWindow() != null, z + " 켜면 마지막 튕김 기록이 나옴" ); shot( z + "_crash", 1 ); if (anyWindow() != null) anyWindow().hide(); SPDSettings.experiment( true ); check( SPDSettings.experiment(), "켠 채로 실험 모드 켜기" ); GamesInProgress.selectedClass = HeroClass.ROGUE; AnotherMode.selected = false; ShatteredPixelDungeon.switchNoFade( HS ); }
		else if (q == k++){ Object o = hsField( "optionsPane" ); ((com.watabou.noosa.Gizmo) o).visible = ((com.watabou.noosa.Gizmo) o).active = true; check( optionsHave( com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( HS, "experiment" ) ), z + " 켜면 실험 모드 버튼" ); }
		else if (q == k++){ shot( z + "_options_on", 1 ); SPDSettings.devTools( false ); check( !SPDSettings.experiment(), "끄면 실험 모드도 꺼짐" ); GamesInProgress.selectedClass = HeroClass.ROGUE; ShatteredPixelDungeon.switchNoFade( HS ); }
		else if (q == k++){ Object o = hsField( "optionsPane" ); ((com.watabou.noosa.Gizmo) o).visible = ((com.watabou.noosa.Gizmo) o).active = true; check( !optionsHave( com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( HS, "experiment" ) ), z + " 끄면 실험 모드 버튼 없음" ); }
		else if (q == k++){ shot( z + "_options_off", 1 ); if (land){ SPDSettings.devTools( true ); log( "REL 문제 " + pBad ); finishAll(); return; } rel = 99; fakeCrash(); Gdx.graphics.setWindowedMode( 1200, 540 ); spAt += 4000; ShatteredPixelDungeon.switchNoFade( TitleScene.class ); }
		rel++;
	}
	boolean auiOn = false, auiWide = false, auiPlay = false; int aui = 0, auiGo = 0;
	Object hsField( String n ) throws Exception { Field f = com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class.getDeclaredField( n ); f.setAccessible( true ); return f.get( Game.scene() ); }
	Object hsCall( String n, Class<?>[] t, Object... a ) throws Exception { Method m = com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class.getDeclaredMethod( n, t ); m.setAccessible( true ); return m.invoke( Game.scene(), a ); }
	void press( Object b ) throws Exception { Class<?> c = b.getClass(); while (true) try { Method m = c.getDeclaredMethod( "onClick" ); m.setAccessible( true ); m.invoke( b ); return; } catch (NoSuchMethodException e){ c = c.getSuperclass(); } }
	void pressHero( HeroClass c ) throws Exception { for (Object o : (ArrayList<?>) hsField( "heroBtns" )){ Field f = o.getClass().getDeclaredField( "cl" ); f.setAccessible( true ); if (f.get( o ) == c){ press( o ); return; } } log( "AUI 단추 없음 문제 " + c ); }
	//기본 캐릭터를 해금 (어나더도 함께 열림)
	static void openHero( HeroClass c ){ c = AnotherMode.base( c ); com.shatteredpixel.shatteredpixeldungeon.Badges.loadGlobal(); for (com.shatteredpixel.shatteredpixeldungeon.Badges.Badge b : com.shatteredpixel.shatteredpixeldungeon.Badges.Badge.values()) if (b.name().equals( "UNLOCK_" + c.name() )) com.shatteredpixel.shatteredpixeldungeon.Badges.unlock( b ); }
	void auiCheck( String what, HeroClass want, boolean another ) throws Exception {
		String r = ""; int bad = 0;
		if (GamesInProgress.selectedClass != want || AnotherMode.selected != another) bad++;
		for (Object o : (ArrayList<?>) hsField( "heroBtns" )){ com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton b = (com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton) o;
			Field f = o.getClass().getDeclaredField( "cl" ); f.setAccessible( true ); HeroClass c = (HeroClass) f.get( o ); boolean black = b.icon() == null;
			if (black != (another && !AnotherMode.exists( c )) || AnotherMode.isGuest( c )) bad++; if (!black && (AnotherMode.available( c ) || !another) && c.isUnlocked() && Math.abs( b.icon().rm - (want == AnotherMode.pick( c, another ) ? 1f : 0.6f) ) > 0.01f) bad++;
			r += " " + c + (black ? ":검정" : ":" + Math.round( b.icon().rm * 100 )); }
		com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton ab = (com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton) hsField( "anotherBtn" ), st = (com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton) hsField( "startBtn" ); com.watabou.noosa.Camera cm = com.watabou.noosa.Camera.main;
		if (!ab.visible || ab.left() < 0 || ab.right() > cm.width || ab.bottom() > cm.height) bad++;
		if (st.visible && ab.left() < st.right() && ab.right() > st.left() && ab.top() < st.bottom() && ab.bottom() > st.top()) bad++;
		if (st.visible != (want != null)) bad++;
		com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock hn = (com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock) hsField( "heroName" ), hd = (com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock) hsField( "heroDesc" );
		if (hn != null && want == null && !hn.text().isEmpty() && (hn.visible || hd.visible)) bad++;
		if (hn != null && want != null && (!hn.visible || !hd.visible || (ab.top() < hd.bottom() && ab.left() < hd.right() && ab.right() > hd.left()))) bad++;
		log( "AUI " + (auiWide ? "가로 " : "세로 ") + what + " 고른 영웅 " + GamesInProgress.selectedClass + " 어나더 " + AnotherMode.selected + " 단추 " + ab.left() + "," + ab.top() + (bad > 0 ? " 문제 " + bad : " 좋음") + r );
	}
	void auiStep() throws Exception {
		String tag = (auiWide ? "wide" : "tall") + aui; Object btn = Game.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene ? hsField( "anotherBtn" ) : null; spAt = System.currentTimeMillis() + 1500; lastReal = System.currentTimeMillis(); int k = 0;
		HeroClass W = HeroClass.WARRIOR, C = HeroClass.CLERIC, D = HeroClass.DUELIST, V = HeroClass.VAMPIRE, K = HeroClass.MAGIC_KNIGHT;
		if (aui == k++){ auiCheck( "처음(고르지 않음)", null, false ); shot( tag, 1 ); press( btn ); }
		else if (aui == k++){ auiCheck( "고르지 않고 어나더", null, true ); shot( tag, 1 ); if (!C.isUnlocked()) pressHero( C ); }
		else if (aui == k++){ if (!auiWide){ log( "AUI 잠긴 뱀파이어 창 " + (anyWindow() == null || C.isUnlocked() ? "없음 문제" : "뜸") ); shot( tag, 1 ); if (anyWindow() != null) anyWindow().hide(); } auiCheck( "잠긴 칸을 눌러도", null, true ); for (HeroClass c : new HeroClass[]{ C, D, HeroClass.MAGE }) openHero( c ); pressHero( C ); }
		else if (aui == k++){ auiCheck( "성직자 칸 = 뱀파이어", V, true ); shot( tag, 1 ); press( btn ); }
		else if (aui == k++){ auiCheck( "뱀파이어에서 기본", C, false ); shot( tag, 1 ); press( btn ); }
		else if (aui == k++){ auiCheck( "성직자에서 어나더", V, true ); pressHero( D ); }
		else if (aui == k++){ auiCheck( "결투자 칸 = 마법 기사", K, true ); shot( tag, 1 ); pressHero( D ); }
		else if (aui == k++){ log( "AUI 정보 창 " + (anyWindow() == null ? "없음 문제" : "뜸") ); shot( tag, 1 ); if (anyWindow() != null) anyWindow().hide(); openHero( HeroClass.ROGUE ); openHero( HeroClass.HUNTRESS ); pressHero( HeroClass.ROGUE ); }
		else if (aui == k++){ auiCheck( "도적 칸 = 유물수집가", HeroClass.COLLECTOR, true ); shot( tag, 1 ); pressHero( HeroClass.HUNTRESS ); }
		else if (aui == k++){ auiCheck( "사냥꾼 칸 = 정령사", HeroClass.ELEMENTALIST, true ); shot( tag, 1 ); press( btn ); }
		else if (aui == k++){ auiCheck( "정령사에서 기본", HeroClass.HUNTRESS, false ); shot( tag, 1 ); pressHero( HeroClass.MAGE ); press( btn ); }
		else if (aui == k++){ auiCheck( "마법사에서 어나더(클리어 없이)", HeroClass.MAGE, true ); shot( tag, 1 ); String r = ""; java.util.HashSet<HeroClass> seen = new java.util.HashSet<>(); for (int i = 0; i < 300; i++){ HeroClass c = (HeroClass) hsCall( "randomHero", new Class<?>[0] ); seen.add( c ); if (AnotherMode.pick( AnotherMode.base( c ), true ) != c || !AnotherMode.available( c )) r += " " + c; } log( "AUI 무작위 어나더 " + seen + (r.isEmpty() && seen.size() == 8 ? " 좋음" : " 문제" + r) ); press( btn ); }
		else if (aui == k++){ auiCheck( "다시 기본", HeroClass.MAGE, false ); String r = ""; java.util.HashSet<HeroClass> seen = new java.util.HashSet<>(); for (int i = 0; i < 300; i++){ HeroClass c = (HeroClass) hsCall( "randomHero", new Class<?>[0] ); seen.add( c ); if (AnotherMode.isGuest( c ) || !c.isUnlocked()) r += " " + c; } log( "AUI 무작위 기본 " + seen + (r.isEmpty() && seen.size() == 8 ? " 좋음" : " 문제" + r) ); }
		else if (!auiWide){ auiWide = true; aui = 0; GamesInProgress.selectedClass = null; AnotherMode.selected = true; Gdx.graphics.setWindowedMode( 2000, 900 ); spAt = System.currentTimeMillis() + 5000; return; }
		//짝지은 영웅 넷으로 실제로 시작 → 다시 시작할 때 어나더 쪽이 열리는지
		else if (aui == k++){ press( btn ); pressHero( new HeroClass[]{ C, D, HeroClass.ROGUE, HeroClass.HUNTRESS }[auiGo] ); GamesInProgress.curSlot = GamesInProgress.firstEmpty(); auiPlay = true; press( hsField( "startBtn" ) ); spAt += 4000; }
		else if (aui == k++){ Hero h = Dungeon.hero; HeroClass want = new HeroClass[]{ V, K, HeroClass.COLLECTOR, HeroClass.ELEMENTALIST }[auiGo]; auiPlay = false; log( "AUI 시작한 판 " + h.heroClass + " another " + h.another + " 이름 " + h.className() + " 그림 " + (h.heroClass.hdSheet()) + (h.heroClass != want || h.another ? " 문제" : " 좋음") ); shot( "play" + auiGo, 1 );
			GamesInProgress.selectedClass = h.heroClass; AnotherMode.selected = false; AnotherMode.follow( h ); ShatteredPixelDungeon.switchNoFade( com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class ); spAt += 2000; }
		else if (aui == k++){ auiCheck( "다시 시작 화면", new HeroClass[]{ V, K, HeroClass.COLLECTOR, HeroClass.ELEMENTALIST }[auiGo], true ); shot( tag + "_" + auiGo, 1 ); if (auiGo++ < 3){ press( btn ); pressHero( HeroClass.TAMER ); aui -= 2; return; } }
		else { finishAll(); return; }
		aui++;
	}
	//영웅 선택 화면: 같은 화면 안에서 영웅을 바꿔 가며 (세로 → 가로) 버튼이 있는 화면과 사라진 화면을 찍음
	long spAt = 0; int spN = 0; boolean spWide = false, spBare = false;
	void splashStep() throws Exception {
		HeroClass[] cs = { HeroClass.WARRIOR, HeroClass.MAGE, HeroClass.TAMER, HeroClass.GAMBLER, HeroClass.MAGE, HeroClass.ROGUE };
		String tag = (spWide ? "wide" : "tall") + spN;
		if (spN > 0 && !spBare){ shot( tag + "_ui", 1 ); Field f = com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class.getDeclaredField( "background" ); f.setAccessible( true ); com.watabou.noosa.Image b = (com.watabou.noosa.Image) f.get( Game.scene() ); com.watabou.noosa.Camera c = com.watabou.noosa.Camera.main;
			log( "SPLASH " + tag + " " + cs[spN - 1] + " 그림 " + b.width + "x" + b.height + " 배율 " + b.scale.x + " 화면 " + c.width + "x" + c.height + " 놓인 곳 " + b.x + "," + b.y + " 크기 " + b.width() + "x" + b.height() + (Math.abs( b.height() - c.height ) > 1 ? " 문제: 높이 안 맞음" : "") );
			spBare = true; spAt = System.currentTimeMillis() + 9000; return; }
		if (spN > 0) shot( tag + "_bare", 1 );
		spBare = false;
		if (spN == cs.length){ if (spWide){ finishAll(); return; } spWide = true; spN = 0; Gdx.graphics.setWindowedMode( 2000, 900 ); spAt = System.currentTimeMillis() + 5000; return; }
		HeroClass cl = cs[spN++]; openHero( cl ); AnotherMode.selected = spN <= 4; GamesInProgress.selectedClass = cl;
		Method m = com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class.getDeclaredMethod( "setSelectedHero", HeroClass.class ); m.setAccessible( true ); m.invoke( Game.scene(), cl );
		m = com.shatteredpixel.shatteredpixeldungeon.scenes.HeroSelectScene.class.getDeclaredMethod( "resetFade" ); m.setAccessible( true ); m.invoke( Game.scene() );
		spAt = System.currentTimeMillis() + 2500;
	}
	int gfix = 0; HeroClass menuCls = HeroClass.TAMER;
	void menus( HeroClass c ){ menuCls = c; menuAt = System.currentTimeMillis() + 3000; try { Dungeon.saveAll(); } catch (Exception e){ log( "SAVE " + e ); } ShatteredPixelDungeon.switchNoFade( TitleScene.class ); }
	void now( Actor a ) throws Exception { call( a, Actor.class, "timeToNow", new Class[0] ); }
	void magusStep( Hero h ) throws Exception {
		slow = 0.6f;
		waitUntil = System.currentTimeMillis() + 900; gs++; int k = 0; lastReal = System.currentTimeMillis(); Mana m = Mana.of( h ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell[] sp = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.values();
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (gs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (gs == ++k){ String q = ""; for (int i = 0; i < 4; i++) if (Dungeon.quickslot.getItem( i ) != null) q += " " + Dungeon.quickslot.getItem( i ).name(); log( "MAGUS 어나더=" + AnotherMode.isMagus( h ) + " 무기=" + h.belongings.weapon + " 막대버프=" + h.buffs( Wand.Charger.class ).size() + " 퀵슬롯=" + q + " 마나 " + m.current() + "/" + m.max() + " 레벨 " + h.lvl + " 특성 " + talents( h ) + " 그림 " + h.heroClass.spritesheet() ); arena( h ); h.pos = at( 0, 2 ); h.sprite.place( h.pos ); h.HT = 100; h.HP = 62; Buff.affect( h, Barrier.class ).setShield( 14 ); Buff.prolong( h, Bless.class, 30 ); Buff.prolong( h, Haste.class, 30 ); Buff.prolong( h, Light.class, 30 ); return; }
		if (gs == ++k){ shot( "hud", 1 ); m.drain( m.current() / 2 ); return; }
		if (gs == ++k){ shot( "hud", 2 ); for (Buff b : h.buffs( Barrier.class )) b.detach(); h.lvl = 30; h.updateHT( true ); h.HP = h.HT; m.fill(); tome( h, 3 );
			//상급 마법 열기: 셋째·넷째 보스 (12-26)
			sch( h, SCH[3] ); int dp = Dungeon.depth; String q = ""; for (int d : new int[]{ 5, 10, 15, 20, 20, 25 }){ Dungeon.depth = d; Mana.onBossSlain(); int n = 0; for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell x : sp) if (x.learned( h )) n++; q += " " + d + "층 보스=" + Mana.bosses( h ) + "/" + n + "개"; } Dungeon.depth = dp; log( "MAGUS 보스 처치로 익힌 마법:" + q ); gi = GI0; return; }
		//마법 스물여덟
		if (gs == ++k){ com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell s = sp[gi]; sch( h, s.school == null ? HeroSubClass.NONE : s.school.sub ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (!(b instanceof Mana || b instanceof Regeneration || b instanceof Hunger)) b.detach();
			foes( h, 1, true, 400 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); int[][] P = { { 0, -1 }, { 1, -1 }, { -1, 0 } }; if (s.name().matches( "FROST_NOVA|BLADE_RING|STATIC_VEIL|EARTHQUAKE|DREAD_WHISPER|CLEANSE|FLAME_CLOAK|INFERNO|ABSOLUTE_ZERO|FROST_ARMOR|BLADE_STORM|STORM_EYE|SOUL_REAP|OVERCHARGE" )) P = new int[][]{ { 0, 2 }, { 1, 2 }, { -1, 3 } }; if (s.name().equals( "STAR_LINK" )) P = new int[][]{ { 0, -1 }, { 3, 1 }, { -2, -1 } };
			for (int i = 0; i < am.length && i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } Dungeon.observe(); m.fill(); m.blinkCd = 0; mana0 = m.current(); a0 = astate( h ); hp0 = new int[am.length]; for (int i = 0; i < am.length; i++) hp0[i] = am[i].HP;
			if (s.name().equals( "LIFE_DRAIN" )) h.HP -= 40; if (s.name().equals( "STAR_LINK" )) for (int[] q : new int[][]{ { -2, -2 }, { 3, 1 }, { 2, -3 }, { -2, 1 } }) com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation.raise( h, at( q[0], q[1] ) ); if (s.name().matches( "STONE_GIANT|FROST_ARMOR" )) for (Mob q : am) q.state = q.HUNTING; if (s.name().equals( "WIND_GUARD" )) log( "MAGUS 회피 전 " + h.defenseSkill( am[0] ) ); if (s.name().equals( "DETONATE" )) Buff.affect( am[0], Burning.class ).reignite( am[0] ); if (s.name().equals( "ABSOLUTE_ZERO" )) Buff.prolong( am[0], Chill.class, 5 ); if (s.name().equals( "CONTAGION" )){ Buff.prolong( am[0], Vulnerable.class, 7 ); Buff.prolong( am[0], Blindness.class, 7 ); } if (s.name().equals( "PHOENIX" )) h.HP -= 40; if (s.name().equals( "SOUL_REAP" )){ h.HP -= 40; am[1].HP = 60; hp0[1] = 60; }
			if (s.name().matches( "STAR_VEIL|SUPERNOVA|STAR_VOLLEY|BLACK_HOLE" )) for (int[] q : new int[][]{ { 0, -1 }, { 1, 0 }, { -2, -2 } }) com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation.raise( h, at( q[0], q[1] ) ); film( "sp" + (gi < 10 ? "0" : "") + gi, s.advanced() ? 13 : 9 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, s );
			if (s.aim != com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.SELF) GameScene.handleCell( s.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.EMPTY ? at( s.name().equals( "BLINK" ) ? 2 : 0, s.name().equals( "BLINK" ) ? 0 : 1 ) : am[0].pos ); waitUntil += s.advanced() ? 1500 : 900; return; }
		if (gs == ++k){ live = 0; com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell s = sp[gi]; if (s.name().equals( "WIND_GUARD" )) log( "MAGUS 회피 뒤 " + h.defenseSkill( am[0] ) ); if (s.name().equals( "STONE_GIANT" )) for (Mob q : Dungeon.level.mobs) if (q.alignment == Char.Alignment.ALLY) log( "MAGUS 거인 " + q.name() + " " + q.HP + "/" + q.HT + " @" + q.pos + " " + q.description().replace( "\n", " " ) ); String r = ""; for (int i = 0; i < am.length; i++) r += " " + (hp0[i] - am[i].HP);
			log( "MAGUS " + gi + " " + s.title() + " 마나 " + (mana0 - m.current()) + "(" + s.cost( h ) + ") 범위 " + (s.damaging() ? s.min( 3 ) + "~" + s.max( 3 ) : "-") + " 피해" + r + " → " + astate( h ) + " 영웅" + buffsOf( h ) ); if (s.name().matches( "METEOR|FIRE_WALL|BLIZZARD|BLADE_RING|STARFALL|STORM_ORB|DREAD_WHISPER|INFERNO|FLAME_CLOAK|THUNDER_MARK|THUNDERCLOUD|QUICKSAND|STONE_GIANT|BLADE_STORM|STORM_EYE|NEBULA|OVERCHARGE|FROST_ARMOR|PENTAGRAM" ) && gfix < 3){ gfix++; film( "sp" + (gi < 10 ? "0" : "") + gi + "x" + gfix, 9 ); if (s.name().equals( "STARFALL" )){ m.fill(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, s ); GameScene.handleCell( gfix == 3 ? at( -3, 2 ) : am[gfix].pos ); } else if (s.name().equals( "OVERCHARGE" )){ com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, sp[0] ); GameScene.handleCell( am[0].pos ); } else h.rest( false ); gs--; return; } gfix = 0; if (++gi < sp.length) gs -= 2; else gi = 0; return; }
		//마도서 없이: 다른 무기를 들면 무색 마법과 학파의 첫 둘만 (12-26)
		if (gs == ++k){ sch( h, SCH[0] ); foes( h, 1, true, 400 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); m.fill(); com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome t = tome( h, 6 ); h.belongings.weapon = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.WornShortsword(); t.collect(); m.act(); now( m ); m.setQuick( sp[7] ); String r = ""; for (int i = 0; i < 8; i++) r += " " + sp[i].title() + "=" + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.canUse( h, sp[i] ); log( "MAGUS 마도서 없이: 강화 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.lvl( h ) + " 배율 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.bareMult( h ) + " 버튼=" + m.actionName() + r ); return; }
		if (gs == ++k){ shot( "bare_hud", 1 ); mana0 = am[0].HP + am[1].HP; com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, sp[4] ); GameScene.handleCell( am[0].pos ); waitUntil += 900; return; }
		if (gs == ++k){ log( "MAGUS 마도서 없이 화염구 피해 " + (mana0 - am[0].HP - am[1].HP) + " 마나 " + m.current() ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome.held( h ), h, false ) ); return; }
		if (gs == ++k){ snap( "bare_wnd" ); closeAll(); com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome t = com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome.held( h ); t.detach( h.belongings.backpack ); h.belongings.weapon = t; t.activate( h ); t.level( 3 ); m.setQuick( sp[0] ); m.act(); now( m ); log( "MAGUS 다시 장착: 버튼=" + m.actionName() );
			for (LinkedHashMap<Talent, Integer> q : h.talents) if (q.containsKey( Talent.BLINK_KNACK )) q.put( Talent.BLINK_KNACK, 2 ); foes( h, 1, true, 400 ); h.pos = at( 0, 1 ); h.sprite.place( h.pos ); int[][] P = { { 0, 0 }, { 1, 1 }, { -1, 2 } }; for (int i = 0; i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } Dungeon.observe(); m.fill(); m.blinkCd = 0; film( "wake", 9 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, sp[3] ); GameScene.handleCell( at( 3, 3 ) ); waitUntil += 900; return; }
		if (gs == ++k){ live = 0; log( "MAGUS 도약의 여파 2점: " + astate( h ) ); for (LinkedHashMap<Talent, Integer> q : h.talents) if (q.containsKey( Talent.BLINK_KNACK )) q.put( Talent.BLINK_KNACK, 0 );
			foes( h, 1, true, 400 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); int[][] P = { { 0, -1 }, { 1, -1 }, { -1, 0 } }; for (int i = 0; i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } Level.set( at( 1, -2 ), Terrain.WALL ); GameScene.updateMap( at( 1, -2 ) ); Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); Dungeon.observe();
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss w = new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss(); w.level( 3 ); w.curCharges = 5; w.identify(); w.collect(); film( "abyss", 26 ); w.execute( h, Wand.AC_ZAP ); GameScene.handleCell( am[0].pos ); waitUntil += 2600; return; }
		if (gs == ++k){ live = 0; log( "MAGUS 나락의 막대: " + astate( h ) ); Level.set( at( 1, -2 ), Terrain.EMPTY ); Dungeon.level.buildFlagMaps(); Dungeon.level.cleanWalls(); GameScene.updateMap(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss.class ) ) ); return; }
		if (gs == ++k){ snap( "abyss_item" ); closeAll(); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (gs == ++k){ snap( "abyss_bag" ); closeAll(); Item w = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss.class ); w.detachAll( h.belongings.backpack ); Dungeon.level.drop( w, at( 2, 2 ) ).sprite.drop(); return; }
		if (gs == ++k){ shot( "abyss_floor", 1 ); com.shatteredpixel.shatteredpixeldungeon.items.Heap q = Dungeon.level.heaps.get( at( 2, 2 ) ); if (q != null) q.destroy(); return; }
		//빠른 시전 버튼: 두 번 누르면 자동 조준
		if (gs == ++k){ sch( h, SCH[0] ); foes( h, 1, true, 400 ); m.fill(); m.doAction(); return; }
		if (gs == ++k){ shot( "aim", 1 ); int b = am[0].HP + am[1].HP; m.doAction(); mana0 = b; waitUntil += 900; return; }
		//마도서 칸을 눌러 발사: 겨눈 뒤 그 칸을 누름 (성서·성배처럼)
		if (gs == ++k){ log( "MAGUS 두 번 누르기 피해 " + (mana0 - am[0].HP - am[1].HP) ); m.fill(); int q = Dungeon.quickslot.getSlot( tome( h, 3 ) ); if (q < 0){ Dungeon.quickslot.setSlot( 0, tome( h, 3 ) ); com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton.refresh(); } com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, sp[4] ); return; }
		if (gs == ++k){ shot( "tomeaim", 1 ); int q = Dungeon.quickslot.getSlot( tome( h, 3 ) ); mana0 = am[0].HP + am[1].HP; Field f = com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton.class.getDeclaredField( "instance" ); f.setAccessible( true ); Object b = ((Object[]) f.get( null ))[q]; Field f2 = b.getClass().getDeclaredField( "slot" ); f2.setAccessible( true ); Object sl = f2.get( b ); log( "MAGUS 마도서 칸 " + q + " 조준 칸 " + com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton.targetingSlot ); call( sl, sl.getClass(), "onClick", new Class[0] ); waitUntil += 900; return; }
		if (gs == ++k){ log( "MAGUS 마도서 칸 누르기 피해 " + (mana0 - am[0].HP - am[1].HP) + " 마나 " + m.current() + "/" + m.max() + " 창=" + (top() != null) ); com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile w = new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile(); Buff.affect( h, ManaArmor.class ); int a = h.HP; h.damage( 20, w ); int b = h.HP; boolean on = h.buff( ManaArmor.class ) != null; h.damage( 20, w ); log( "MAGUS 마나 아머: 마법 20 → " + (a - b) + " 남음=" + on + " 다시 20 → " + (b - h.HP) );
			h.HP = h.HT; int dr = 0; for (int i = 0; i < 2000; i++) dr += h.drRoll(); Buff.affect( h, ManaArmor.class ); int dr2 = 0; for (int i = 0; i < 2000; i++) dr2 += h.drRoll(); h.buff( ManaArmor.class ).detach(); log( "MAGUS 방어력 평균 " + dr / 2000f + " → 마나 아머 " + dr2 / 2000f );
			String r = ""; for (int lv : new int[]{ 1, 5, 10, 20, 30 }){ h.lvl = lv; r += " " + lv + "레벨 " + m.max() + "/아머 " + ManaArmor.power( h ); } h.lvl = 30; log( "MAGUS 최대 마나" + r ); m.drain( 999 ); int t = 0; while (m.current() < m.max() && t < 400){ m.act(); t++; } now( m ); log( "MAGUS 텅 빈 마나가 차는 데 " + t + "턴" );
			String p = ""; for (int lv : new int[]{ 0, 3, 6, 10 }) p += " +" + lv + ":" + sp[0].min( lv ) + "~" + sp[0].max( lv ) + "/" + sp[1].min( lv ) + "~" + sp[1].max( lv ); log( "MAGUS 매직 미사일/슬래시" + p );
			all( h, 2 ); log( "MAGUS 특성 2점: 최대 마나 " + m.max() + " 미사일 값 " + sp[0].cost( h ) + " 화염구 값 " + sp[4].cost( h ) + " 블링크 " + sp[3].range( h ) + "타일" ); all( h, 0 ); m.fill(); return; }
		//마력 해방
		if (gs == ++k){ h.armorAbility = new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease(); Talent.initArmorTalents( h ); int c0 = sp[4].cost( h ); com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor ca = com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor.upgrade( h, new PlateArmor() ); ca.charge = 100; h.belongings.armor = ca; film( "release", 6 ); ca.execute( h, "ABILITY" ); log( "MAGUS 갑옷 " + ca.getClass().getSimpleName() + " 동작 " + ca.actions( h ) + " 해방=" + com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease.active( h ) + " 화염구 값 " + c0 + "→" + sp[4].cost( h ) + " 충전 " + ca.charge ); return; }
		//창
		if (gs == ++k){ live = 0; for (Buff b : h.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease.Released.class )) b.detach(); m.drain( 40 ); h.lvl = 16; bosses( m, 3 ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (gs == ++k){ snap( "spells" ); sch( h, HeroSubClass.NONE ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, true ) ); return; }
		if (gs == ++k){ snap( "spellsinfo" ); info( tome( h, 3 ) ); return; }
		if (gs == ++k){ snap( "tome" ); com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire g = new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire(); g.collect(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, g ) ); return; }
		if (gs == ++k){ snap( "grimoire" ); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire.class ).execute( h, "STUDY" ); return; }
		if (gs == ++k){ shot( "schools", 1 ); coinFits( "학파 고르기" ); tap( "뇌전학파" ); return; }
		if (gs == ++k){ shot( "school", 1 ); coinFits( "뇌전학파 묻는 창" ); tap( "네, 이 학파를" ); waitUntil += 1500; return; }
		if (gs == ++k){ log( "MAGUS 고른 뒤 " + h.subClass + " 책 남음=" + (h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire.class ) != null) + " 특성 " + talents( h ) ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (gs == ++k){ snap( "spells2" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( sp[14].icon( true ), sp[14].title(), sp[14].desc( h, 3 ) ) ); return; }
		if (gs == ++k){ snap( "desc" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero() ); return; }
		if (gs == ++k){ snap( "hero" ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero(); show( w ); ((com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed) w).select( 1 ); return; }
		if (gs == ++k){ snap( "talents" ); pages( h, HeroClass.MAGE, "", 0 ); return; }
		if (gs == ++k){ shot( "about", 1 ); coinFits( "마도사 소개" ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane q = scroll( top() ); if (q != null) q.scrollTo( 0, q.content().height() - q.height() ); return; }
		if (gs == ++k){ shot( "about", 2 ); pages( h, HeroClass.MAGE, "", 1 ); return; }
		if (gs == ++k){ snap( "about_tal" ); pages( h, HeroClass.MAGE, "", 2 ); return; }
		if (gs == ++k){ snap( "about_sub" ); pages( h, HeroClass.MAGE, "", 3 ); return; }
		if (gs == ++k){ snap( "about_abil" ); String r = ""; for (HeroSubClass s : SCH){ Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.MAGE, s ); show( w ); coinFits( s.title() ); } return; }
		if (gs == ++k){ snap( "subinfo" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		//새 학파 둘의 마법 창과 가장 긴 설명 (12-26 새벽)
		if (gs == ++k){ snap( "bag" ); h.lvl = 30; bosses( m, 4 ); sch( h, HeroSubClass.STAR_SCHOOL ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (gs == ++k){ snap( "star_spells" ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell q = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.STAR_LINK; show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( q.icon( true ), q.title(), q.desc( h, 3 ) ) ); coinFits( "성좌 연결" ); return; }
		if (gs == ++k){ snap( "star_desc" ); sch( h, HeroSubClass.ECLIPSE_SCHOOL ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (gs == ++k){ snap( "dark_spells" ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.MAGE, HeroSubClass.ECLIPSE_SCHOOL ); show( w ); return; }
		if (gs == ++k){ snap( "dark_sub" ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.MAGE, HeroSubClass.STAR_SCHOOL ); show( w ); return; }
		if (gs == ++k){ snap( "star_sub" ); closeAll(); Bundle b = new Bundle(); b.put( "subClass", "TIME_SCHOOL" ); log( "MAGUS 예전 저장: TIME_SCHOOL → " + HeroSubClass.load( b, "subClass" ) + " FLASH_STEP → " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.load( "FLASH_STEP" ) ); sch( h, HeroSubClass.STAR_SCHOOL ); arena( h ); foes( h, 1, true, 400 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos );
			for (int[] q : new int[][]{ { -3, -2 }, { 3, -2 }, { 3, 2 }, { -3, 2 }, { 0, -3 } }) com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation.raise( h, at( q[0], q[1] ) ); shot( "sky", 1 ); waitUntil += 1500; return; }
		if (gs == ++k){ shot( "sky", 2 ); String r = ""; for (Buff b : h.buffs()) if (b instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation) r = b.desc().replace( "\n", " / " ); log( "MAGUS 별자리 버프: " + r ); m.fill(); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		//저장하고 다시 불러오기
		if (gs == ++k){ closeAll(); m.drain( 33 ); m.setQuick( sp[12] ); log( "MAGUS 저장 전 마나 " + m.current() + "/" + m.max() + " " + h.subClass + " 빠른 " + m.quick() ); Dungeon.saveAll(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); waitUntil += 4000; return; }
		if (gs == ++k){ log( "MAGUS 저장 뒤 별 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation.of( h ).size() ); shot( "sky", 3 ); log( "MAGUS 저장 뒤 마나 " + m.current() + "/" + m.max() + " " + h.subClass + " 빠른 " + m.quick() + " 무기=" + h.belongings.weapon + " 어나더=" + h.another + " 특성 " + talents( h ) ); arena( h ); shot( "reload", 1 ); Messages.setup( Languages.ENGLISH ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (gs == ++k){ snap( "en_spells" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools( new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire(), h ) ); return; }
		if (gs == ++k){ snap( "en_schools" ); Messages.setup( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (gs == ++k){ shot( "land_hud", 1 ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (gs == ++k){ snap( "land_spells" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools( new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire(), h ) ); return; }
		if (gs == ++k){ snap( "land_schools" ); pages( h, HeroClass.MAGE, "", 2 ); return; }
		if (gs == ++k){ snap( "land_sub" ); pages( h, HeroClass.MAGE, "", 0 ); return; }
		if (gs == ++k){ snap( "land_about" ); SPDSettings.interfaceSize( 1 ); ShatteredPixelDungeon.seamlessResetScene(); waitUntil += 4000; return; }
		if (gs == ++k){ shot( "big_hud", 1 ); SPDSettings.interfaceSize( 0 ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		menus( HeroClass.MAGE );
	}

	void knightStep( Hero h ) throws Exception {
		slow = 0.6f;
		waitUntil = System.currentTimeMillis() + 900; gs++; int k = 0; lastReal = System.currentTimeMillis(); Swordsmanship s = Swordsmanship.of( h ); KnightGuard g = h.buff( KnightGuard.class ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt[] art = com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.values();
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (gs == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (gs == ++k){ log( "KNIGHT 어나더=" + AnotherMode.isKnight( h ) + " 갑옷=" + h.belongings.armor + " 인장=" + h.belongings.armor.checkSeal() + " 방어막 " + g.shielding() + "/" + g.maxShield() + " 전사방어막=" + h.buff( com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal.WarriorShield.class ) + " 특성 " + talents( h ) + " 레벨 " + h.lvl ); arena( h ); return; }
		if (gs == ++k){ shot( "hud", 1 ); g.decShield( g.shielding() ); String r = ""; int t = 0, last = 0; while (g.shielding() < g.maxShield() && t < 2000){ g.act(); t++; if (g.shielding() != last){ last = g.shielding(); r += " " + t; } } now( g ); log( "KNIGHT 방어막이 차는 턴(" + g.maxShield() + "까지):" + r );
			r = ""; for (int lv : new int[]{ 1, 5, 10, 20, 30 }){ h.lvl = lv; r += " " + lv + ":" + g.maxShield(); } h.lvl = 20; log( "KNIGHT 레벨별 방어막" + r ); h.updateHT( true ); h.HP = h.HT; Longsword w = new Longsword(); w.level( 2 ); w.identify(); h.belongings.weapon = w; return; }
		//자세: 피해·받는 피해·집중·튕기기
		if (gs == ++k){ foes( h, 1, true, 1000000 ); double[] d = new double[2], q = new double[2]; for (int z = 0; z < 2; z++){ if (z == 1) s.swap(); long b = am[0].HP; for (int i = 0; i < 400; i++) h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); d[z] = (b - am[0].HP) / 400.; g.decShield( g.shielding() ); h.HP = h.HT = 100000; for (int i = 0; i < 100; i++) h.damage( 40, am[0] ); q[z] = (100000 - h.HP) / 100.; h.updateHT( true ); h.HP = h.HT; }
			log( "KNIGHT 공격 자세 평균 피해 " + d[0] + " 받음(40) " + q[0] + " / 방어 자세 " + d[1] + " 받음 " + q[1] + " 기세 " + s.momentum() ); int t = 0; while (!s.focused() && t < 50){ s.act(); t++; } now( s ); int hp = h.HP + h.shielding(), mo; s.spendMomentum( 9 ); film( "parry", 7 ); boolean hit = am[0].attack( h, 1, 0, 1 ); log( "KNIGHT 집중까지 " + t + "턴, 튕김=" + !hit + " 피해 " + (hp - h.HP - h.shielding()) + " 기세 " + s.momentum() + " 집중 남음=" + s.focused() + " 다시 " + s.focusLeft() + "턴" ); return; }
		if (gs == ++k){ live = 0; shot( "guard", 1 ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (gs == ++k){ snap( "arts" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( new com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon( s.actionIcon() ), s.name(), s.desc() + "\n\n" + Messages.get( com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts.class, "help" ) ) ); return; }
		if (gs == ++k){ snap( "help" ); if (s.guarding()) s.swap(); return; }
		//검술 기술 열둘
		if (gs == ++k){ com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt a = art[gi]; sch( h, a.style.sub ); foes( h, 1, true, 3000 ); h.pos = at( 0, 2 ); h.sprite.place( h.pos ); int[][] P = { { 0, 1 }, { 1, 1 }, { -1, 1 } }; if (a.name().equals( "STEP_IN" )) P = new int[][]{ { 0, -2 }, { 2, 0 }, { -2, 0 } }; if (a.name().equals( "FLASH_CUT" )) P = new int[][]{ { 0, 1 }, { 0, 0 }, { 1, 0 } };
			for (int i = 0; i < am.length && i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } Dungeon.observe(); s.gainMomentum( 9 ); if (a.style == com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle.EAST) s.setIai( 4 ); hp0 = new int[am.length]; for (int i = 0; i < am.length; i++) hp0[i] = am[i].HP; mana0 = s.momentum();
			film( "art" + (gi < 10 ? "0" : "") + gi, 9 ); a.use( h ); if (h.ready) if (a.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.Aim.FOE || a.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.Aim.LEAP || a.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.Aim.THROW) GameScene.handleCell( am[0].pos ); else if (a.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.Aim.DASH) GameScene.handleCell( at( 0, -1 ) ); waitUntil += 1800; return; }
		if (gs == ++k){ live = 0; com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt a = art[gi]; String r = ""; for (int i = 0; i < am.length; i++) r += " " + (hp0[i] - am[i].HP); log( "KNIGHT " + gi + " " + a.style.title() + " · " + a.title() + " 기세 " + mana0 + "→" + s.momentum() + " 피해" + r + " → " + astate( h ) + " 영웅" + buffsOf( h ) + " 차례=" + h.ready ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Swordsmanship.Bulwark || b instanceof Barrier) b.detach(); if (++gi < art.length) gs -= 2; else gi = 0; return; }
		//유파마다 평타 네 번: 휘두르는 모습
		if (gs == ++k){ int st = gi / 4, nn = gi % 4; if (nn == 0){ sch( h, STY[st] ); foes( h, 1, true, 100000 ); h.pos = at( 0, 1 ); h.sprite.place( h.pos ); int[][] P = { { 1, 1 }, { 1, 0 }, { -1, 1 } }; for (int i = 0; i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon w = st % 2 == 0 ? new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.KnightLongsword() : new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greatsword(); w.identify(); h.belongings.weapon = w; h.belongings.secondWep = null; if (st == 4){ h.belongings.secondWep = new Hwando(); h.belongings.secondWep.identify(); } Dungeon.observe(); } if (st == 2) s.setIai( nn ); film( "sty" + st + nn, 9 ); Mob e = am[nn == 3 ? 2 : nn == 1 ? 1 : 0]; h.handle( e.pos ); h.next(); waitUntil += 700; return; }
		if (gs == ++k){ live = 0; log( "KNIGHT 평타 " + STY[gi / 4] + " " + gi % 4 + " " + astate( h ) ); if (++gi < 24) gs -= 2; else gi = 0; return; }
		//유파마다: 연격·거합·되받아치기
		if (gs == ++k){ String r = ""; sch( h, STY[1] ); foes( h, 1, true, 100000 ); for (int i = 0; i < 7; i++){ h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); r += " " + s.flurry() + "(" + Math.round( 100 * h.attackDelay() ) + ")"; } for (int i = 0; i < 4; i++) s.act(); now( s ); log( "KNIGHT 연격" + r + " 4턴 뒤 " + s.flurry() );
			sch( h, STY[2] ); r = ""; for (int i = 0; i < 6; i++){ s.act(); r += " " + s.peekIai(); } now( s ); double x = 0, y = 0; for (int i = 0; i < 200; i++){ s.setIai( 4 ); long b = am[0].HP; h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); x += b - am[0].HP; b = am[0].HP; h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); y += b - am[0].HP; } log( "KNIGHT 거합" + r + " 4 실은 피해 " + x / 200 + " 없는 피해 " + y / 200 );
			for (int z = 1; z < 4; z++){ sch( h, STY[z] ); if (!s.guarding()) s.swap(); s.fillFocus(); s.setIai( 0 ); } sch( h, STY[3] ); s.swap(); s.swap(); int t = 0; while (!s.focused() && t < 30){ s.act(); t++; } now( s ); log( "KNIGHT 근위 집중 " + t + "턴" ); am[0].HP = 100000; film( "riposte", 9 ); am[0].attack( h, 1, 0, 1 ); h.rest( false ); waitUntil += 900; return; }
		if (gs == ++k){ live = 0; log( "KNIGHT 되받아치기(근위) 적 체력 " + am[0].HP + "/100000 쌓인 횟수 " + s.grudge() ); sch( h, STY[1] ); s.fillFocus(); am[0].HP = 100000; am[0].attack( h, 1, 0, 1 ); h.rest( false ); waitUntil += 900; return; }
		if (gs == ++k){ log( "KNIGHT 되받아치기(남부) 적 체력 " + am[0].HP + "/100000" ); h.HP = 10; g.decShield( g.shielding() ); film( "hold", 8 ); h.damage( 500, am[0] ); int a = h.HP; h.damage( 500, am[0] ); log( "KNIGHT 버티기: 500 피해 → 체력 " + a + ", 같은 턴 또 500 → " + h.HP + " 살아 있음=" + h.isAlive() + " 남은 힘=" + g.standReady() + " 버프" + buffsOf( h ) ); return; }
		if (gs == ++k){ h.HP = h.HT; h.rest( false ); h.next(); return; }
		if (gs == ++k){ live = 0; log( "KNIGHT 한 턴 뒤 버프" + buffsOf( h ) + " 다시 버틸 수 있나=" + KnightGuard.hold( h ) ); GameScene.bossSlain(); log( "KNIGHT 보스 처치 뒤 힘=" + g.standReady() + " 두 번 처치해도 최대 1" ); all( h, 3 ); s.act(); now( s ); log( "KNIGHT 특성 최대: 방어막 " + g.maxShield() + " 연격 최대 " + s.flurryCap() ); all( h, 0 ); return; }
		//갑옷 바꿔 입기: 인장 옮기기, 저장
		if (gs == ++k){ shot( "slain", 1 ); h.belongings.armor.level( 0 ); h.belongings.armor.upgrade(); com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal bs2 = h.belongings.armor.detachSeal(); log( "KNIGHT 떼어 낸 인장 " + bs2 + " 최대 " + g.maxShield() ); MailArmor ma = new MailArmor(); ma.identify(); h.belongings.armor = ma; ma.affixSeal( bs2 ); g.act(); now( g ); log( "KNIGHT 옮겨 붙임 " + ma + " 최대 " + g.maxShield() + " 전사방어막=" + h.buff( com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal.WarriorShield.class ) ); info( ma ); return; }
		if (gs == ++k){ snap( "armor" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.CompleteSeal() ); return; }
		if (gs == ++k){ snap( "seal" ); sch( h, STY[gi] ); s.gainMomentum( 9 ); if (gi % 2 == 1) s.swap(); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (gs == ++k){ snap( "arts" + gi ); if (++gi < 5) gs -= 2; else gi = 0; return; }
		if (gs == ++k){ sch( h, HeroSubClass.NONE ); TengusMask tm = new TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (gs == ++k){ snap( "mask" ); h.belongings.getItem( TengusMask.class ).choose( HeroSubClass.EAST_IAI ); waitUntil += 1500; return; }
		if (gs == ++k){ log( "KNIGHT 전직 " + h.subClass + " 특성 " + talents( h ) ); shot( "chosen", 1 ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero(); show( w ); ((com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed) w).select( 1 ); return; }
		if (gs == ++k){ snap( "talents" ); pages( h, HeroClass.WARRIOR, "", 0 ); return; }
		if (gs == ++k){ shot( "about", 1 ); coinFits( "기사단장 소개" ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane q = scroll( top() ); if (q != null) q.scrollTo( 0, q.content().height() - q.height() ); return; }
		if (gs == ++k){ shot( "about", 2 ); pages( h, HeroClass.WARRIOR, "", 1 ); return; }
		if (gs == ++k){ snap( "about_tal" ); pages( h, HeroClass.WARRIOR, "", 2 ); return; }
		if (gs == ++k){ snap( "about_sub" ); for (int z = 1; z < 6; z++){ show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.WARRIOR, STY[z] ) ); coinFits( STY[z].title() ); } return; }
		if (gs == ++k){ snap( "subinfo" ); s.gainMomentum( 3 ); if (!s.guarding()) s.swap(); s.fillFocus(); log( "KNIGHT 저장 전 기세 " + s.momentum() + " 자세 " + s.guarding() + " 집중 " + s.focused() + " 방어막 " + g.shielding() + " 힘 " + g.standReady() ); Dungeon.saveAll(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); waitUntil += 4000; return; }
		if (gs == ++k){ log( "KNIGHT 저장 뒤 기세 " + s.momentum() + " 자세 " + s.guarding() + " 집중 " + s.focused() + " 방어막 " + g.shielding() + " 힘 " + g.standReady() + " " + h.subClass + " 인장 " + h.belongings.armor.checkSeal() + " 특성 " + talents( h ) ); arena( h ); shot( "reload", 1 ); Messages.setup( Languages.ENGLISH ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (gs == ++k){ snap( "en_arts" ); Messages.setup( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (gs == ++k){ shot( "land_hud", 1 ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (gs == ++k){ snap( "land_arts" ); pages( h, HeroClass.WARRIOR, "", 0 ); return; }
		if (gs == ++k){ snap( "land_about" ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		menus( HeroClass.WARRIOR );
	}
	//마도사 수류학파 (12-26): 마법 여덟(피해·자리·물이 된 칸·화면), 물 위의 마나, 물방울 감옥 터뜨리기, 분신이 적을 끄는지, 소용돌이, 창, 저장
	int waS = 0, waI = 0, waT = 0; Mob waM; String waP = "";
	int wetCells(){ int n = 0; for (int x = -5; x <= 5; x++) for (int y = -4; y <= 4; y++) if (Dungeon.level.water[at( x, y )]) n++; return n; }
	void dry(){ for (int x = -5; x <= 5; x++) for (int y = -4; y <= 4; y++) Level.set( at( x, y ), Terrain.EMPTY ); Dungeon.level.buildFlagMaps(); GameScene.updateMap(); }
	//왕도의 예고(ChampionStrike): 몇 걸음 안에 안전한 칸으로 가는 길의 첫 걸음. -1 가만히 있어도 됨, -2 길이 없음
	String strikesOf( Hero h ) throws Exception { String r = ""; Field f = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class.getDeclaredField( "cells" ); f.setAccessible( true ); int w = Dungeon.level.width(); for (Char ch : Actor.chars()) for (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike q : ch.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class )){ HashSet<Integer> in = new HashSet<>(); for (int c : (int[]) f.get( q )) in.add( c ); r += " [" + ch.getClass().getSimpleName() + " " + ch.alignment + " 남은 " + q.cooldown() + " 둘레 "; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++){ int c = h.pos + dx + dy * w; r += in.contains( c ) ? "X" : Actor.findChar( c ) != null ? "o" : Dungeon.level.passable[c] ? "." : "#"; } r += "]"; } return r; }
	boolean holds = false;
	int flee( Hero h ) throws Exception {
		Level l = Dungeon.level; ArrayList<int[]> cs = new ArrayList<>(); ArrayList<Integer> when = new ArrayList<>(); int last = 0;
		Field f = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class.getDeclaredField( "cells" ); f.setAccessible( true );
		for (Char ch : Actor.chars()) if (ch.alignment != Char.Alignment.ALLY) for (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike q : ch.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class )){ int t = (int) Math.floor( q.cooldown() + 0.01f ) + 1; cs.add( (int[]) f.get( q ) ); when.add( t ); last = Math.max( last, t ); }
		if (cs.isEmpty()) return -1; HashSet<Integer>[] hot = new HashSet[last + 1]; for (int t = 0; t <= last; t++){ hot[t] = new HashSet<>(); for (int i = 0; i < cs.size(); i++) if (when.get( i ) == t) for (int c : cs.get( i )) hot[t].add( c ); }
		HashMap<Integer, Integer> now = new HashMap<>(); now.put( h.pos, h.pos ); boolean stuck = h.buff( Roots.class ) != null || h.paralysed > 0;
		for (int t = 1; t <= last; t++){ HashMap<Integer, Integer> nx = new HashMap<>(); for (int c : now.keySet()){ int first = now.get( c ); if (!hot[t].contains( c )) nx.put( c, t == 1 ? c : first ); if (stuck) continue; for (int n : PathFinder.NEIGHBOURS8){ int d = c + n; if (l.passable[d] && !l.avoid[d] && Actor.findChar( d ) == null && !hot[t].contains( d ) && !nx.containsKey( d )) nx.put( d, t == 1 ? d : first ); } } now = nx; }
		if (now.isEmpty()) return -2; HashSet<Integer> first = new HashSet<>( now.values() ); if (holds && first.contains( h.pos )) return -1; Mob best = null; int bd = 999;
		for (Mob m : l.mobs){ if (m.alignment != Char.Alignment.ENEMY || !m.isAlive() || !l.heroFOV[m.pos] || m.isInvulnerable( Hero.class )) continue; int d = l.distance( h.pos, m.pos ); if (d < bd){ bd = d; best = m; } }
		if (first.contains( h.pos ) && (best == null || bd <= 1)) return best == null ? -3 : best.pos;
		int to = -1; float score = 1e9f; for (int c : first){ float v = best == null ? 0 : l.trueDistance( c, best.pos ) + (c == h.pos ? 0.3f : 0); if (v < score){ score = v; to = c; } } return to == h.pos ? -3 : to;
	}

	//왕도: 거리(기사단) → 광장. 참을 돌려주면 이 턴은 여기서 끝, 거짓이면 보통 싸움(예고 칸을 피하며 가까운 적을 침)
	int ciS = 0, ciT = 0, ciN = 0; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight kn; long filmAt = 0;
	String knights(){ int up = 0, dn = 0; for (Mob q : Dungeon.level.mobs) if (q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight){ if (((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight) q).downed()) dn++; else up++; } return "선 기사 " + up + " 쓰러진 기사 " + dn + " 죽임 " + com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.slain + " 돌려보냄 " + com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.spared; }
	void put( Hero h, int x, int y ){ h.pos = x + y * Dungeon.level.width(); h.sprite.place( h.pos ); Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); }
	void pick( int i ) throws Exception { Window w = top(); Class<?> c = w.getClass(); w.hide(); while (true) try { Method m = c.getDeclaredMethod( "onSelect", int.class ); m.setAccessible( true ); m.invoke( w, i ); return; } catch (NoSuchMethodException e){ c = c.getSuperclass(); } }
	com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight near( Hero h, boolean down ){ com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight b = null; for (Mob q : Dungeon.level.mobs) if (q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight && ((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight) q).downed() == down && (b == null || Dungeon.level.distance( q.pos, h.pos ) < Dungeon.level.distance( b.pos, h.pos ))) b = (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight) q; return b; }
	void beside( Hero h, Mob m ){ for (int n : PathFinder.NEIGHBOURS8) if (Dungeon.level.passable[m.pos + n] && Actor.findChar( m.pos + n ) == null){ put( h, (m.pos + n) % Dungeon.level.width(), (m.pos + n) / Dungeon.level.width() ); return; } }
	void freeze( boolean on ){ for (Mob q : Dungeon.level.mobs) if (q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight && !((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight) q).downed()) q.state = on ? q.PASSIVE : q.WANDERING; }
	boolean cityStep( Hero h ) throws Exception {
		slow = 0.6f; if (live > 0 && System.currentTimeMillis() - filmAt > 1500) live = 0; lastReal = System.currentTimeMillis(); Level l = Dungeon.level; if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 ); int k = 0; if (ciT > 0 && lastHP > 0 && h.HP < lastHP){ taken += lastHP - h.HP; maxHit = Math.max( maxHit, lastHP - h.HP ); } h.HP = lastHP = h.HT;
		if (ciT > 0){ ciT--; if (ciT == 0) log( "CITY 싸운 뒤 " + knights() + " 받은 피해 " + taken + " 가장 큰 " + maxHit + " 갇힘 " + trapped + " 피함 " + dodges ); else { for (Mob q : l.mobs) if (q.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class ) != null) shot( "aim", 3 ); return false; } }
		waitUntil = System.currentTimeMillis() + 700; ciS++;
		if (ciS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return true; }
		if (ciS == ++k){ for (int n : PathFinder.NEIGHBOURS8) if (l.passable[l.exit() + n] && Actor.findChar( l.exit() + n ) == null){ put( h, (l.exit() + n) % l.width(), (l.exit() + n) / l.width() ); break; } log( "CITY 1층 계단 " + l.getClass().getSimpleName() ); for (Mob q : l.mobs.toArray( new Mob[0] )) if (q.alignment == Char.Alignment.ENEMY) q.destroy(); h.handle( l.exit() ); h.next(); waitUntil += 1500; ciN = 0; return true; }
		if (ciS == ++k){ if (top() == null && ciN++ < 5){ ciS--; h.handle( l.exit() ); h.next(); waitUntil += 1200; } else ciN = 0; return true; }
		if (ciS == ++k){ log( "CITY 창 " + (top() == null ? "없음 문제" : top().getClass().getSimpleName()) ); shot( "out", 1 ); if (top() != null){ coinFits( "out" ); pick( 0 ); } waitUntil += 5000; return true; }
		if (ciS == ++k){ log( "CITY 도착 " + l.getClass().getSimpleName() + " 가지 " + Dungeon.branch + " " + l.width() + "x" + l.height() + " " + knights() + " 이동 막힘=" + !Dungeon.interfloorTeleportAllowed() + (l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.CitadelStreetLevel ? "" : " 문제") ); shot( "arrive", 1 );
			PathFinder.buildDistanceMap( h.pos, l.passable ); String r = ""; for (Mob q : l.mobs) if (PathFinder.distance[q.pos] == Integer.MAX_VALUE) r += " 못 가는 기사 " + q.pos; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : l.heaps.valueList()){ if (PathFinder.distance[q.pos] == Integer.MAX_VALUE) r += " 못 가는 물건"; System.out.println( "   물건 " + q.type + " " + q.items ); } log( "CITY 길 성문까지 " + PathFinder.distance[l.exit()] + r + (PathFinder.distance[l.exit()] == Integer.MAX_VALUE || !r.isEmpty() ? " 문제" : "") ); freeze( true ); return true; }
		int[][] V = { { 21, 40 }, { 21, 33 }, { 5, 31 }, { 21, 26 }, { 21, 20 }, { 5, 19 }, { 14, 9 }, { 38, 13 }, { 21, 7 }, { 21, 3 } };
		if (ciS == ++k){ freeze( true ); put( h, V[ciN][0], V[ciN][1] ); if (Dungeon.level.solid[h.pos]) log( "CITY 벽 속 " + ciN ); return true; }
		if (ciS == ++k){ shot( "view" + ciN, 1 ); if (++ciN < V.length) ciS -= 2; else ciN = 0; return true; }
		if (ciS == ++k){ Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 4500; return true; }
		if (ciS == ++k){ int[][] W = { { 21, 38 }, { 21, 25 }, { 21, 13 }, { 21, 4 } }; put( h, W[ciN][0], W[ciN][1] ); waitUntil += 300; return true; }
		if (ciS == ++k){ shot( "wide" + ciN, 1 ); if (++ciN < 4) ciS -= 2; else ciN = 0; return true; }
		//무릎 꿇기 → 저장 → 죽일지 묻는 창
		if (ciS == ++k){ freeze( true ); put( h, 21, 30 ); kn = near( h, false ); beside( h, kn ); int e = h.exp + h.lvl * 1000; film( "kneel", 10 ); filmAt = System.currentTimeMillis(); kn.damage( 500, h ); log( "CITY 쓰러뜨림 " + kn.name() + " 무릎=" + kn.downed() + " 체력 " + kn.HP + " " + kn.alignment + " 경험치 " + e + "→" + (h.exp + h.lvl * 1000) + (kn.downed() && l.mobs.contains( kn ) ? "" : " 문제") ); kn.damage( 500, h ); Buff.affect( kn, Poison.class ); log( "CITY 더 때려도 체력 " + kn.HP + " 효과" + buffsOf( kn ) + " " + kn.description().replace( "\n", " " ) ); h.rest( false ); waitUntil += 1500; return true; }
		if (ciS == ++k){ live = 0; reload(); return true; }
		if (ciS == ++k){ h.HT = GOD; h.HP = GOD; kn = near( h, true ); log( "CITY 저장 뒤 " + knights() + (kn == null ? " 문제" : "") ); shot( "reloaded", 1 ); if (kn != null) h.handle( kn.pos ); h.next(); waitUntil += 1200; return true; }
		if (ciS == ++k){ shot( "ask", 1 ); if (top() == null){ log( "CITY 묻는 창 없음 문제" ); return true; } coinFits( "ask" ); film( "kill", 10 ); filmAt = System.currentTimeMillis(); pick( 0 ); waitUntil += 2500; return true; }
		if (ciS == ++k){ live = 0; log( "CITY 죽인 뒤 " + knights() + (com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.slain == 1 ? "" : " 문제") ); shot( "killed", 1 ); return true; }
		//10턴 두면 돌아감
		if (ciS == ++k){ freeze( true ); kn = near( h, false ); beside( h, kn ); kn.damage( 500, h ); ciN = 0; return true; }
		if (ciS == ++k){ freeze( true ); ciN++; if (l.mobs.contains( kn )){ if (ciN == 10){ film( "recall", 10 ); filmAt = System.currentTimeMillis(); } if (ciN < 14){ ciS--; h.rest( false ); waitUntil += ciN >= 10 ? 1200 : 0; return true; } } live = 0; log( "CITY 돌아가기까지 " + (ciN - 1) + "턴 " + knights() + (com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.spared == 1 ? "" : " 문제") ); ciN = 0; return true; }
		//진짜 싸움 160턴
		if (ciS == ++k){ freeze( false ); put( h, 21, 41 ); taken = maxHit = trapped = dodges = 0; h.HT = h.HP = lastHP = GOD; ciT = 160; return true; }
		//기사마다 능력 (쇠뇌 겨눔·미늘창 두 칸)
		if (ciS == ++k){ if (!(l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.CitadelStreetLevel)) return true; for (Mob q : l.mobs.toArray( new Mob[0] )) if (l.distance( q.pos, l.exit() ) < 12 && !(q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC)) q.destroy(); if (l.distance( h.pos, l.exit() ) > 2) put( h, 21, 3 ); h.handle( l.exit() ); h.next(); waitUntil += 2500; if (ciN++ < 5 && l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.CitadelStreetLevel) ciS--; else ciN = 0; return true; }
		if (ciS == ++k){ String r = ""; for (Mob q : l.mobs) r += " " + q.getClass().getSimpleName() + "@" + q.pos % l.width() + "," + q.pos / l.width(); log( "CITY 광장 " + l.getClass().getSimpleName() + r + (l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel ? "" : " 문제") ); shot( "square", 1 ); put( h, 15, 19 ); l.occupyCell( h ); waitUntil += 800; return true; }
		if (ciS == ++k){ shot( "sealed", 1 ); log( "CITY 잠김=" + l.locked + " 뒷길 " + l.passable[15 + 22 * l.width()] ); reload(); return true; }
		if (ciS == ++k){ log( "CITY 보스전 저장 뒤 잠김=" + Dungeon.level.locked ); shot( "square2", 1 ); String r = ""; for (HeroClass c : HeroClass.values()){ HeroClass o = h.heroClass; h.heroClass = c; r += " " + c + "=" + com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.forHero( h ).getSimpleName(); h.heroClass = o; } log( "CITY 직업별 보스" + r ); return true; }
		if (ciS == ++k){ Method m = DevRemote.class.getDeclaredMethod( "chooseRegion", boolean.class ); m.setAccessible( true ); m.invoke( new DevRemote(), true ); waitUntil += 600; return true; }
		if (ciS == ++k){ snap( "remote" ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4500; return true; }
		if (ciS == ++k){ Method m = DevRemote.class.getDeclaredMethod( "chooseRegion", boolean.class ); m.setAccessible( true ); m.invoke( new DevRemote(), true ); waitUntil += 600; return true; }
		if (ciS == ++k){ snap( "remote_p" ); for (Mob q : l.mobs) if (q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion) show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( q ) ); return true; }
		if (ciS == ++k){ snap( "bossinfo" ); next(); return true; }
		return true;
	}

	//직업별 보스: 광장으로 바로 가서 봇이 예고를 피하며 싸움. 기술마다 겨눈 화면과 터지는 화면을 찍음
	boolean champWon = false, champFilm = false; HashMap<Integer, Integer> champMoves = new HashMap<>(); int chS = 0, champTry = 0, champAt = 0;
	//결말로 넘어가지 않고 창만 지움
	void closeQuiet() throws Exception { Window w = top(); if (w != null) w.killAndErase(); }
	boolean champStep( Hero h, Sc s ) throws Exception {
		slow = 0.7f; if (live > 0 && System.currentTimeMillis() - filmAt > 1300) live = 0; Level l = Dungeon.level; int which = s.name.charAt( 9 ) - '0'; Class[] all = { com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalCommander.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.TowerArchmage.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.GuildMaster.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.ElfArcher.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.ChosenHero.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Saint.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Dragoon.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Astrologer.class };
		if (turns == 1){ chS = 0; champTry = 0; champWon = false; champMoves.clear(); live = 0; Gdx.graphics.setWindowedMode( 2000, 900 ); com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel.devBoss = all[which]; com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.travelFresh( 11 ); waitUntil = System.currentTimeMillis() + 5000; return true; }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion b = null; for (Mob m : l.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion && !((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion) m).friend()) b = (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion) m;
		if (turns == 2){ log( "CHAMP " + (b == null ? "없음 문제" : b.getClass().getSimpleName() + " " + b.name() + " 체력 " + b.HT) ); put( h, 15, 18 ); l.occupyCell( h ); waitUntil = System.currentTimeMillis() + 900; return true; }
		if (turns == 3) shot( "face", 1 );
		if (b != null){ Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.class.getDeclaredField( "move" ); f.setAccessible( true ); int m = f.getInt( b ); if (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( b )){ int n = champMoves.containsKey( m ) ? champMoves.get( m ) : 0; champMoves.put( m, n + 1 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); if (n % 9 == 0) shot( "a" + m + (b.second() ? "x" : ""), 2 ); if (n % 9 == 0 || n == 1){ film( "f" + m + (b.second() ? "x" : ""), n == 0 ? 6 : 10 ); filmAt = System.currentTimeMillis(); } } }
		com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel sq = l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel ? (com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel) l : null; long now = System.currentTimeMillis(); lastReal = now;
		//무릎을 꿇음 → 성문은 잠김 → 저장 → 죽이거나 보내 줌 → 성문 → (나를 위해면) 그림자 → 결말
		if (chS == 0 && b != null && b.downed()){ chS = 1; champWon = true; log( "CHAMP 이김 " + turns + "턴 받은 피해 " + taken + " 가장 큰 " + maxHit + " 갇힘 " + trapped + " 피함 " + dodges + " 기술 " + champMoves + " 체력 " + b.HP + " " + b.alignment + " 문 잠김=" + (l.map[l.exit()] == Terrain.LOCKED_EXIT) + " 층 잠김=" + l.locked + " 체력바=" + com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar.isAssigned() + (l.map[l.exit()] != Terrain.LOCKED_EXIT || l.locked ? " 문제" : "") ); shot( "down", 1 ); film( "down", 8 ); filmAt = now; for (Mob q : l.mobs.toArray( new Mob[0] )) if (q != b) q.destroy(); waitUntil = now + 1800; h.rest( false ); return true; }
		if (chS == 1){ chS = 2; live = 0; put( h, 15, 6 ); h.handle( l.exit() ); h.next(); waitUntil = now + 1500; return true; }
		if (chS == 2){ chS = 3; log( "CHAMP 정하기 전 성문: 창 " + (top() == null ? "없음" : "뜸 문제") + " 자리 " + h.pos / l.width() ); shot( "hint", 1 ); reload(); return true; }
		if (chS == 3){ chS = 4; h.HT = h.HP = lastHP = GOD; log( "CHAMP 저장 뒤 무릎=" + (b == null ? "없음 문제" : b.downed() + " " + b.alignment + " " + b.description().replace( "\n", " " )) + " 잠김=" + l.locked ); if (b == null){ finishAll(); return true; } beside( h, b ); shot( "knelt", 1 ); h.handle( b.pos ); h.next(); waitUntil = now + 1300; return true; }
		if (chS == 4){ chS = 5; if (top() == null){ log( "CHAMP 묻는 창 없음 문제" ); finishAll(); return true; } shot( "judge", 1 ); coinFits( "judge" ); film( "judged", 10 ); filmAt = now; pick( which % 2 ); waitUntil = now + 2500; return true; }
		if (chS == 5){ chS = 6; live = 0; boolean ok = b == null && l.map[l.exit()] == Terrain.UNLOCKED_EXIT && com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.judged && (which % 2 == 0 ? com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.slain == 1 : com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.spared == 1); log( "CHAMP " + (which % 2 == 0 ? "죽임" : "보내줌") + " 죽임 " + com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.slain + " 보냄 " + com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.spared + " 문 열림=" + (l.map[l.exit()] == Terrain.UNLOCKED_EXIT) + (ok ? "" : " 문제") ); shot( "open", 1 ); put( h, 15, 6 ); h.handle( l.exit() ); h.next(); waitUntil = now + 2500; return true; }
		if (chS == 6){ if (top() == null && champTry++ < 4){ h.handle( l.exit() ); h.next(); waitUntil = now + 1500; return true; } chS = 7; champTry = 0; log( "CHAMP 결말 창 " + (top() == null ? "없음 문제" : top().getClass().getSimpleName()) ); if (top() == null){ finishAll(); return true; } shot( "end", 1 ); coinFits( "end" ); pick( which / 2 % 2 == 0 ? 1 : 0 ); waitUntil = now + 1200; if (which / 2 % 2 == 1) chS = 20; return true; }
		if (chS == 7){ chS = 8; if (top() == null){ log( "CHAMP 그림자 이야기 창 없음 문제" ); finishAll(); return true; } shot( "tale", 1 ); coinFits( "tale" ); film( "rise", 12 ); filmAt = now; top().hide(); taken = maxHit = trapped = dodges = 0; champMoves.clear(); waitUntil = now + 2200; return true; }
		if (chS == 8){ chS = 9; live = 0; log( "CHAMP 그림자 " + (b == null ? "없음 문제" : b.name() + " 체력 " + b.HT + " " + b.description().replace( "\n", " " )) + " 잠김=" + l.locked + " 문 닫힘=" + (l.map[l.exit()] == Terrain.LOCKED_EXIT) + " 영웅 " + h.pos % l.width() + "," + h.pos / l.width() + (b == null || !l.locked || l.map[l.exit()] != Terrain.LOCKED_EXIT ? " 문제" : "") ); shot( "shadow", 1 ); champAt = turns; if (which == 0){ reload(); return true; } return false; }
		if (chS == 9){ h.HT = GOD; if (b != null) return false; chS = 10; log( "CHAMP 그림자 이김 " + (turns - champAt) + "턴 받은 피해 " + taken + " 가장 큰 " + maxHit + " 갇힘 " + trapped + " 피함 " + dodges + " 기술 " + champMoves + " 문 열림=" + (l.map[l.exit()] == Terrain.UNLOCKED_EXIT) + " 잠김=" + l.locked + (sq == null || !sq.freed() ? " 문제" : "") ); shot( "freed", 1 ); waitUntil = now + 1500; h.rest( false ); return true; }
		if (chS == 10){ chS = 11; put( h, 15, 6 ); h.handle( l.exit() ); h.next(); waitUntil = now + 2500; return true; }
		if (chS == 11){ if (top() == null && champTry++ < 4){ h.handle( l.exit() ); h.next(); waitUntil = now + 1500; return true; } chS = 20; if (top() == null){ log( "CHAMP 나가는 창 없음 문제" ); finishAll(); return true; } shot( "free", 1 ); coinFits( "free" ); pick( 0 ); waitUntil = now + 1500; return true; }
		if (chS == 20){ chS = 21; if (top() == null){ log( "CHAMP 결말 글 없음 문제" ); finishAll(); return true; } shot( "ending", 1 ); coinFits( "ending" ); if (idx < list.size() - 1){ closeQuiet(); next(); return true; } top().hide(); waitUntil = now + 4000; surfaceAt = 1; return true; }
		if (chS >= 21) return true;
		if (turns > 590) log( "CHAMP 못 끝냄 " + turns + " 받은 피해 " + taken + " 기술 " + champMoves );
		return false;
	}

	//어두운 그림자 (12-26): 직업 열여섯(어나더 포함) 모두로 끝까지 싸움. S면 강한 보스 + 두 번째 전직·갑옷 능력
	static final HeroClass[] WHO = { HeroClass.WARRIOR, HeroClass.WARRIOR, HeroClass.MAGE, HeroClass.MAGE, HeroClass.ROGUE, HeroClass.COLLECTOR, HeroClass.HUNTRESS, HeroClass.ELEMENTALIST, HeroClass.DUELIST, HeroClass.MAGIC_KNIGHT, HeroClass.CLERIC, HeroClass.VAMPIRE, HeroClass.TAMER, HeroClass.TAMER, HeroClass.GAMBLER, HeroClass.GAMBLER };
	static boolean other( int i ){ return i == 1 || i == 3 || i == 13 || i == 15; }
	void become( Hero h, int who, int k ){
		h.another = other( who ); h.heroClass = WHO[who]; h.talents.clear(); HeroSubClass[] subs = h.heroClass.subClasses(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility[] arms = h.heroClass.armorAbilities();
		as( h, WHO[who], subs[k % subs.length], other( who ) ); h.armorAbility = arms[k % arms.length]; ((com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite) h.sprite).disguise( h.heroClass );
		if (WHO[who] == HeroClass.TAMER){
			com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule cap = com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get(); if (cap == null){ cap = other( who ) ? new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault() : new com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule(); if (!cap.collect()) h.belongings.backpack.items.add( cap ); }
			cap = com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get(); if (cap == null) log( "DARK 캡슐 없음 문제" ); else { cap.stored.clear(); int n = 0; if (other( who )) for (int st : new int[]{ 1, 2, 3, 4, 5 }) cap.stored.add( TamerPartner.create( SummonMob.random( st ), 22, 700 + n++, null, false, null ) ); else for (Class c : new Class[]{ Gnoll.class, Crab.class, Bat.class, Brute.class }) cap.stored.add( TamerPartner.create( c, 22, 700 + n++, null, false, null ) ); }
		}
	}
	com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow dark(){ for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow) return (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow) m; return null; }
	void toSquare(){ com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel.devBoss = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow.class; com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.travelFresh( 11 ); waitUntil = System.currentTimeMillis() + 5000; }
	void aimShots( String tag, int each ) throws Exception {
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark(); if (b == null || !com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( b )) return;
		Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.class.getDeclaredField( "move" ); f.setAccessible( true ); int m = f.getInt( b ); int n = champMoves.containsKey( m ) ? champMoves.get( m ) : 0; champMoves.put( m, n + 1 ); com.watabou.noosa.Camera.main.snapTo( Dungeon.hero.sprite.center() );
		if (n % each == 0){ shot( tag + m + (b.second() ? "x" : ""), 2 ); film( tag + "f" + m + (b.second() ? "x" : ""), 8 ); filmAt = System.currentTimeMillis(); }
	}
	boolean darkStep( Hero h, Sc s ) throws Exception {
		slow = 0.7f; if (live > 0 && System.currentTimeMillis() - filmAt > 1300) live = 0; long now = System.currentTimeMillis(); lastReal = now; Level l = Dungeon.level; int who = Integer.parseInt( s.name.substring( 8, 10 ) );
		if (turns == 1){ champWon = false; champMoves.clear(); live = 0; Gdx.graphics.setWindowedMode( 2000, 900 ); become( h, who, s.name.endsWith( "S" ) ? 1 : 0 ); toSquare(); return true; }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark();
		if (turns == 2){ log( "DARK " + h.heroClass + (h.another ? " 어나더" : "") + " " + h.subClass + " " + h.armorAbility.name() + " " + (b == null ? "그림자 없음 문제" : b.known() + " 체력 " + b.HT + " " + b.description().replace( "\n", " " )) ); put( h, 15, 16 ); l.occupyCell( h ); if (b != null) b.awaken(); waitUntil = now + 900; return true; }
		if (turns == 3) shot( "face", 1 );
		aimShots( "a", 9 );
		if (b == null){ log( "DARK 이김 " + h.heroClass + (h.another ? " 어나더" : "") + " " + turns + "턴 받은 피해 " + taken + " 가장 큰 " + maxHit + " 갇힘 " + trapped + " 피함 " + dodges + " 기술 " + champMoves + (l.map[l.exit()] == Terrain.UNLOCKED_EXIT && !l.locked ? "" : " 문제") ); live = 0; next(); return true; }
		if (turns > 590) log( "DARK 못 끝냄 " + h.heroClass + " 체력 " + b.HP + " 받은 피해 " + taken + " 기술 " + champMoves );
		return false;
	}
	//멀리서 활만 쏘는 싸움 (12-27): A 피하지도 않고 제자리에서 쏘기만, B 예고 칸은 피하며 쏘기. 그림자가 가만히 서 있기만 하는지 셈 (S는 강한 보스 + 두 번째 전직·갑옷 능력)
	int amPos = -1, amIdle = 0, amStood = 0, amSteps = 0, amShots = 0, amFilms = 0; String amWas = ""; TreeMap<String, Integer> amDid = new TreeMap<>();
	boolean aimsStep( Hero h, Sc s ) throws Exception {
		slow = 0.7f; if (live > 0 && System.currentTimeMillis() - filmAt > 1500) live = 0; long now = System.currentTimeMillis(); lastReal = now; Level l = Dungeon.level; int who = Integer.parseInt( s.name.substring( 8, 10 ) );
		if (turns == 1){ live = 0; amPos = -1; amIdle = amStood = amSteps = amShots = amFilms = 0; amWas = ""; amDid.clear(); holds = true; Gdx.graphics.setWindowedMode( 675, 1500 ); become( h, who, s.name.endsWith( "S" ) ? 1 : 0 ); toSquare(); return true; }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark();
		if (turns == 2){ log( "AIMS " + h.heroClass + (h.another ? " 어나더" : "") + " " + h.subClass + " " + h.armorAbility.name() + " " + b.known() + " 체력 " + b.HT + " " + b.description().replace( "\n", " " ) ); put( h, 15, 16 ); l.occupyCell( h ); b.awaken(); waitUntil = now + 900; return true; }
		if (b == null || turns > 400){ log( "AIMS " + s.name + (b == null ? " 이김 " : " 못 끝냄 체력 " + b.HP + " ") + turns + "턴 화살 " + amShots + " 받은 피해 " + taken + " 가장 큰 " + maxHit + " 갇힘 " + trapped + " 피함 " + dodges + " | 그림자: 겨누지 않은 턴 " + amIdle + " 가운데 떨어져 서 있기만 " + amStood + " 옮김 " + amSteps + " | 기술 " + amDid ); live = 0; holds = false; next(); return true; }
		boolean pend = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( b ); Method md = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow.class.getDeclaredMethod( "doing" ); md.setAccessible( true ); String t = "" + md.invoke( b );
		if (amPos != -1 && b.pos != amPos) amSteps++;
		if (!pend){ amIdle++; if (b.pos == amPos && l.distance( b.pos, h.pos ) > 1) amStood++; amWas = ""; }
		else { if (!t.equals( amWas )) amDid.merge( t, 1, Integer::sum ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); if (live == 0 && amFilms < 16 && (t.matches( "UNDERFOOT|SPLIT" ) && !t.equals( amWas ) && amDid.get( t ) <= 3 || t.matches( "BOW" ) && amDid.get( t ) <= 2)){ amFilms++; shot( t.toLowerCase(), 3 ); film( t.toLowerCase(), 9 ); filmAt = now; } amWas = t; }
		amPos = b.pos;
		return false;
	}
	void aimsShoot( Hero h, Sc s ) throws Exception {
		if (s.name.charAt( 10 ) == 'B'){ int to = flee( h ); if (to == -2){ trapped++; log( "TRAPPED 활 t" + turns + " 속박=" + (h.buff( Roots.class ) != null) + " 마비=" + h.paralysed + strikesOf( h ) ); } else if (to >= 0){ dodges++; go( h, to ); return; } }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark(); if (b == null || !Dungeon.level.heroFOV[b.pos]){ h.rest( false ); return; }
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow bow = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ThrowerBelt.bow(); if (h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.class ) == null){ bow.identify(); h.belongings.backpack.items.add( 0, bow ); }
		amShots++; bow.setCurrent( h ); bow.knockArrow().cast( h, b.pos );
	}
	//30레벨 뇌전학파 마도사(마도서 +10, 갑옷 특성 3/3/0/4)가 그림자를 몇 턴에 잡는지 (12-27): 0 뇌운만 계속, 1 마법을 골고루. 갑옷 능력은 충전되는 대로 사용
	int vtMana = 0, vtUse = 0, vtAt = 0; TreeMap<String, Integer> vtDid = new TreeMap<>(); com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor vtArmor;
	boolean voltStep( Hero h, Sc s ) throws Exception {
		slow = 0.7f; long now = System.currentTimeMillis(); lastReal = now; Level l = Dungeon.level; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark();
		if (turns == 1){ live = 0; vtMana = vtUse = 0; vtDid.clear(); for (Buff q : h.buffs()) if (q.type == Buff.buffType.POSITIVE && !(q instanceof Mana)) q.detach(); Gdx.graphics.setWindowedMode( 675, 1500 ); h.talents.clear(); as( h, HeroClass.MAGE, HeroSubClass.STORM_SCHOOL, true ); h.lvl = 30; h.armorAbility = new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease(); Talent.initArmorTalents( h ); all( h, 9 );
			for (LinkedHashMap<Talent, Integer> t : h.talents) for (Talent k : t.keySet()) if (k == Talent.OUTPOURING || k == Talent.THIN_WALLS) t.put( k, 3 ); else if (k == Talent.ENDLESS_TIDE) t.put( k, 0 ); else if (k == Talent.HEROIC_ENERGY) t.put( k, 4 );
			com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome t = new com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome(); t.level( 10 ); t.identify(); h.belongings.weapon = t; vtArmor = com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor.upgrade( h, new PlateArmor() ); h.belongings.armor = vtArmor; vtArmor.charge = 100; vtArmor.activate( h );
			((com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite) h.sprite).disguise( h.heroClass ); Mana m = Buff.affect( h, Mana.class ); bosses( m, 4 ); m.fill(); toSquare(); return true; }
		if (turns == 2){ Mana m = Mana.of( h ); m.fill(); vtArmor.charge = 100; log( "VOLT " + h.subClass + " 마나 " + m.current() + "/" + m.max() + " 뇌운 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.THUNDERCLOUD.min( 10 ) + "-" + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.THUNDERCLOUD.max( 10 ) + " 소모 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.THUNDERCLOUD.cost( h ) + " 능력 충전 " + h.armorAbility.chargeUse( h ) + " 그림자 체력 " + b.HT + " " + h.armorAbility.desc().replace( "\n", " " ) ); put( h, 15, 16 ); l.occupyCell( h ); b.awaken(); waitUntil = now + 900; return true; }
		if (b == null || turns > 300){ log( "VOLT " + s.name + (b == null ? " 이김 " : " 못 끝냄 체력 " + b.HP + " ") + (turns - 2) + "턴 능력 " + vtUse + "번 쓴 마나 " + vtMana + " 받은 피해 " + taken + " 마법 " + vtDid ); next(); return true; }
		if (turns % 5 == 0) log( "  volt t" + turns + " 그림자 " + b.HP + "/" + b.HT + " 마나 " + Mana.of( h ).current() + " 해방=" + (h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease.Released.class ) != null) + " 뇌운 " + clouds( h ) );
		return false;
	}
	int clouds( Hero h ){ int n = 0; for (Buff q : h.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts.Zone.class )) n++; return n; }
	void voltCast( Hero h, Sc s ) throws Exception {
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark(); Mana m = Mana.of( h ); if (b == null || !Dungeon.level.heroFOV[b.pos]){ h.rest( false ); return; }
		if (turns == 9 || turns == 15) shot( "volt", 1 );
		if (h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease.Released.class ) == null && vtArmor.charge >= h.armorAbility.chargeUse( h )){ vtUse++; h.armorAbility.use( vtArmor, h ); return; }
		ArrayList<com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell> want = new ArrayList<>(); if (s.name.charAt( 8 ) == '0' || clouds( h ) == 0) want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.THUNDERCLOUD );
		if (s.name.charAt( 8 ) == '1'){ if (h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts.Overcharge.class ) == null) want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.OVERCHARGE ); if (b.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts.ThunderMark.class ) == null) want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.THUNDER_MARK ); want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.STORM_ORB ); }
		want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.THUNDER_SPEAR ); want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.CHAIN ); want.add( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.MISSILE );
		for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell p : want) if (p.cost( h ) <= m.current()){ vtMana += p.cost( h ); vtDid.merge( p.name(), 1, Integer::sum ); Method mb = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.class.getDeclaredMethod( "begin", Hero.class, com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.class, int.class ); mb.setAccessible( true ); mb.invoke( null, h, p, p.aim == com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.SELF ? h.pos : b.pos ); return; }
		h.rest( false );
	}
	//살려 보낸 보스가 그림자와의 싸움을 거듦 (12-27): 보스 여덟마다 나타남·버프·싸움·퇴각·승리 뒤·결말 글. surf는 결말 화면 (0~7 보스마다, 8 유령과 함께, 9 다시 혼자, 10 아무도 없음, 11~12 가로)
	static final Class[] PALS = { com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalCommander.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.TowerArchmage.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.GuildMaster.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.ElfArcher.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.ChosenHero.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Saint.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Dragoon.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Astrologer.class };
	static final int[] PALHERO = { 0, 3, 4, 7, 9, 11, 13, 15 }; int surfI = 0, frS = 0, frAt = 0, frLeft = -1, frShadow = 0; boolean frGone = false;
	com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion pal(){ for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion && ((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion) m).friend()) return (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion) m; return null; }
	String palState( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion p ){ return p == null ? "없음" : p.name() + " " + p.HP + "/" + p.HT + " " + p.alignment + " 국면2=" + p.second() + " 자리 " + p.pos % Dungeon.level.width() + "," + p.pos / Dungeon.level.width() + (p.downed() ? " 무릎" : ""); }
	void graceTest( Hero h, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion b ){
		com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace g = h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.class ); if (g == null){ log( "FRIEND 버프 없음 문제" ); return; }
		int took = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.taken( h, 100 ); long sum = 0; for (int i = 0; i < 4000; i++) sum += com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.dealt( b, 100, h );
		String r = "FRIEND 버프 " + g.kind() + " " + g.name() + " 받는 100→" + took + " 주는 100→" + sum / 4000f + " 속도 " + h.speed() + " 반드시 맞음=" + (b.defenseSkill( h ) == 0);
		if (g.kind() == com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.Kind.MANA){ Mana m = h.buff( Mana.class ); if (m != null){ m.drain( 60 ); int a = m.current(); for (int i = 0; i < 10; i++) g.act(); r += " 마나 " + a + "→" + m.current() + "/" + m.max(); } }
		if (g.kind() == com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.Kind.PRAYER){ h.HP = h.HT / 2; int a = h.HP; for (int i = 0; i < 10; i++) g.act(); r += " 10턴 회복 " + (h.HP - a) + "/" + h.HT; h.HP = h.HT; }
		if (g.kind() == com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.Kind.CARDS){ for (int k = 0; k < 6; k++){ h.HP = h.HT / 2; int a = h.HP; for (int i = 0; i < 10; i++) g.act(); sum = 0; for (int i = 0; i < 100; i++) sum += com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.dealt( b, 100, h ); r += " [아이콘 " + g.icon() + " 받는 " + com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.taken( h, 100 ) + " 주는 " + sum / 100 + " 회복 " + (h.HP - a) + "]"; } h.HP = h.HT; }
		log( r + " " + g.desc().replace( "\n", " " ) );
	}
	boolean friendStep( Hero h, Sc s ) throws Exception {
		slow = 0.7f; if (live > 0 && System.currentTimeMillis() - filmAt > 1300) live = 0; long now = System.currentTimeMillis(); lastReal = now; Level l = Dungeon.level; int which = s.name.charAt( 10 ) - '0'; int k = 0;
		if (turns == 1){ frS = 0; frGone = false; champMoves.clear(); champTry = 0; live = 0; Gdx.graphics.setWindowedMode( 2000, 900 ); become( h, PALHERO[which], s.name.endsWith( "S" ) ? 1 : 0 ); if (which == 1) Buff.affect( h, Mana.class ).fill(); com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel.devBoss = null; com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.travelFresh( 11 ); com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.judged = true; com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.setFriend( PALS[which] ); waitUntil = now + 5000; return true; }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion p = pal(); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark(); com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace g = h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.class );
		if (frS == 0){ frS = 1; put( h, 15, 6 ); h.handle( l.exit() ); h.next(); waitUntil = now + 2500; return true; }
		if (frS == 1){ if (top() == null && champTry++ < 4){ h.handle( l.exit() ); h.next(); waitUntil = now + 1500; return true; } if (top() == null){ log( "FRIEND 결말 창 없음 문제" ); next(); return true; } frS = 2; pick( 1 ); waitUntil = now + 1200; return true; }
		if (frS == 2){ frS = 3; if (top() == null){ log( "FRIEND 이야기 창 없음 문제" ); next(); return true; } film( "come", 14 ); filmAt = now + 800; top().hide(); taken = maxHit = trapped = dodges = 0; waitUntil = now + 2300; return true; }
		if (frS == 3){ frS = 4; live = 0; h.HT = h.HP = lastHP = GOD; log( "FRIEND 나타남 " + palState( p ) + " 영웅 " + h.heroClass + " " + h.subClass + " " + h.pos % l.width() + "," + h.pos / l.width() + " 그림자 " + (b == null ? "없음" : b.HP + "/" + b.HT) + " 잠김=" + l.locked + (p == null || b == null || g == null ? " 문제" : "") ); shot( "here", 1 ); if (p == null || b == null || g == null){ next(); return true; } graceTest( h, b ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( p ) ); waitUntil = now + 700; return true; }
		if (frS == 4){ frS = 5; snap( "info" ); if (g != null) show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( g ) ); waitUntil = now + 700; return true; }
		if (frS == 5){ frS = 6; snap( "buff" ); frAt = turns; frShadow = b == null ? 0 : b.HP; return false; }
		if (frS == 6){
			int t = turns - frAt; h.HT = GOD;
			if (which == 0 && t == 6){ log( "FRIEND 저장 전 " + palState( p ) + " 버프 " + (g == null ? "없음" : g.name()) ); reload(); return true; }
			if (which == 0 && t == 7) log( "FRIEND 저장 뒤 " + palState( p ) + " 버프 " + (g == null ? "없음 문제" : g.name()) + " 체력바=" + com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar.isAssigned() );
			if (which == 4 && t == 10 && b != null){ h.damage( 99999, b ); log( "FRIEND 용사의 앙크: 체력 " + h.HP + "/" + h.HT + " 살아 있음=" + h.isAlive() + " 버프 남음=" + (h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.class ) != null) ); shot( "ankh", 1 ); h.HP = lastHP = h.HT; }
			if (p != null && !p.downed()){ Field f = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.class.getDeclaredField( "move" ); f.setAccessible( true ); int m = f.getInt( p ); if (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( p )){ int n = champMoves.containsKey( m ) ? champMoves.get( m ) : 0; champMoves.put( m, n + 1 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); if (n < 2){ shot( "p" + m, 2 ); film( "pf" + m, 8 ); filmAt = now; } } }
			if (p != null && p.downed() && frLeft != idx){ frLeft = idx; shot( "kneel", 1 ); film( "leave", 10 ); filmAt = now; }
			if (p == null && !frGone){ frGone = true; log( "FRIEND 퇴각 " + t + "턴 그림자 " + frShadow + "→" + (b == null ? 0 : b.HP) + " 턴마다 " + (frShadow - (b == null ? 0 : b.HP)) / (float) Math.max( 1, t ) + " 버프 " + (g == null ? which == 4 ? "씀" : "없음 문제" : g.name()) + " 기술 " + champMoves ); shot( "gone", 1 ); }
			if (b != null){ if (t % 20 == 0) System.out.println( "   친구 " + palState( p ) + " 그림자 " + b.HP ); return false; }
			frS = 7; log( "FRIEND 이김 " + t + "턴 " + (frGone ? "" : "곁에 남음 ") + palState( p ) + " 턴마다 " + frShadow / (float) Math.max( 1, t ) + " 받은 피해 " + taken + " 가장 큰 " + maxHit + " 갇힘 " + trapped + " 기술 " + champMoves + " 문 열림=" + (l.map[l.exit()] == Terrain.UNLOCKED_EXIT) + " 버프 사라짐=" + (g == null) ); shot( "after", 1 ); live = 0; h.rest( false ); waitUntil = now + 1500; return true;
		}
		if (frS == 7){ frS = 8; if (p != null){ int a = p.pos; beside( h, p ); int c = h.pos; p.interact( h ); log( "FRIEND 이긴 뒤 " + palState( p ) + " 버프=" + g + " 자리 바꿈=" + (h.pos == a && p.pos == c) ); shot( "stand", 1 ); } put( h, 15, 6 ); h.handle( l.exit() ); h.next(); champTry = 0; waitUntil = now + 2500; return true; }
		if (frS == 8){ if (top() == null && champTry++ < 4){ h.handle( l.exit() ); h.next(); waitUntil = now + 1500; return true; } frS = 9; if (top() == null){ log( "FRIEND 나가는 창 없음 문제" ); next(); return true; } pick( 0 ); waitUntil = now + 1200; return true; }
		if (frS == 9){ frS = 10; if (which > 0 || top() == null){ log( "FRIEND 결말 글 " + (top() == null ? "없음 문제" : "뜸") ); shot( "ending", 1 ); if (top() != null) coinFits( "ending" ); closeQuiet(); next(); return true; } shot( "ending", 1 ); coinFits( "ending" ); closeQuiet(); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil = now + 4500; return true; }
		if (frS == 10){ frS = 11; com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.slain = 1; for (Method m : InvertedDungeon.class.getDeclaredMethods()) if (m.getName().equals( "ending" )){ m.setAccessible( true ); m.invoke( null, true ); } waitUntil = now + 1500; return true; }
		if (frS == 11){ frS = 12; shot( "ending_p", 1 ); if (top() != null) coinFits( "ending_p" ); closeQuiet(); com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel.slain = 0; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion q = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.comeBack( PALS[7] ); com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.give( h, q ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace.class ) ) ); waitUntil = now + 800; return true; }
		if (frS == 12){ frS = 13; snap( "buff_p" ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion q = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.comeBack( PALS[7] ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( q ) ); waitUntil = now + 800; return true; }
		snap( "info_p" ); next(); return true;
	}

	//기술 하나하나: 모든 직업·전직·갑옷 능력을 돌며 새로 나오는 기술마다 두 국면에서 한 번씩 쓰게 함. 넷으로 나눠 맡음
	ArrayList<int[]> trPlan = null; int trAt = 0, trWait = 0, trSeen = 0, trDmg = 0; HashSet<Object> trDone = new HashSet<>(); String trName = ""; boolean trBusy = false;
	boolean trickStep( Hero h, Sc s ) throws Exception {
		slow = 1f; if (live > 0 && System.currentTimeMillis() - filmAt > 900) live = 0; long now = System.currentTimeMillis(); lastReal = now; Level l = Dungeon.level; int part = s.name.charAt( 9 ) - '0';
		Class C = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion.class, D = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow.class;
		if (turns == 1){ Gdx.graphics.setWindowedMode( 1200, 900 ); trPlan = new ArrayList<>(); trAt = 0; trBusy = false; int n = 0; HashSet<Object> all = new HashSet<>();
			for (int w = 0; w < 16; w++){ become( h, w, 0 ); int most = Math.max( h.heroClass.subClasses().length, h.heroClass.armorAbilities().length );
				for (int k = 0; k < most; k++){ become( h, w, k ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow t = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow(); String r = ""; for (Object o : t.known()) r += " " + o + "=" + t.title( (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow.Trick) o ); if (part == 0) log( "TRICK 표 " + h.heroClass + (h.another ? "+" : "") + " " + h.subClass + " / " + h.armorAbility.getClass().getSimpleName() + " :" + r + (r.contains( "DARK_CUT" ) || r.contains( "NO TEXT" ) || r.contains( "!!!" ) ? " 문제" : "") );
					for (int j = 0; j < t.known().size(); j++) if (all.add( t.known().get( j ) )) if (n++ % 4 == part) trPlan.add( new int[]{ w, k, j } ); } }
			log( "TRICK 모두 " + all.size() + " 이번 몫 " + trPlan.size() ); become( h, 0, 0 ); toSquare(); return true; }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow b = dark(); if (b == null){ log( "TRICK 그림자 없음 문제" ); next(); return true; }
		if (turns == 2){ put( h, 15, 14 ); l.occupyCell( h ); b.awaken(); waitUntil = now + 900; return true; }
		Field fm = C.getDeclaredField( "move" ), fw = C.getDeclaredField( "wait" ), fc = C.getDeclaredField( "combo" ), fs = C.getDeclaredField( "slip" ), f2 = C.getDeclaredField( "second" ), fl = C.getDeclaredField( "last" ), fk = D.getDeclaredField( "known" ), ft = D.getDeclaredField( "stance" ); for (Field f : new Field[]{ fm, fw, fc, fs, f2, fl, fk, ft }) f.setAccessible( true );
		boolean pend = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( b ), idle = !pend && fc.getInt( b ) == 0 && ft.getInt( b ) == 0;
		b.HP = f2.getBoolean( b ) ? b.HT / 2 - 5 : b.HT; if (b.buff( Barrier.class ) != null && idle) b.buff( Barrier.class ).detach(); if (h.buff( Roots.class ) != null) h.buff( Roots.class ).detach();
		if (trBusy){ trWait++; if (pend) trSeen++; if (pend && trSeen % 3 == 1){ com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); shot( trName, 3 ); } if (pend && trSeen == 1){ film( trName + "_f", 7 ); filmAt = now; }
			if (idle && trWait > 1 || trWait > 24){ log( "TRICK " + trName + " 예고 " + trSeen + "번 " + trWait + "턴 받은 피해 " + (taken - trDmg) + (trSeen == 0 ? " 안 씀 문제" : "") + (trWait > 24 ? " 안 끝남 문제" : "") ); trBusy = false; trAt++; } }
		if (!trBusy){
			if (trAt >= trPlan.size() * 2){ log( "TRICK 끝 " + trAt / 2 + "개 갇힘 " + trapped + " 피함 " + dodges + " 받은 피해 " + taken + " 가장 큰 " + maxHit ); live = 0; next(); return true; }
			int[] q = trPlan.get( trAt / 2 ); boolean two = trAt % 2 == 1; if (!two){ become( h, q[0], q[1] ); int c = b.pos; b.sprite.killAndErase(); b.sprite = null; b.tier = h.tier(); GameScene.addSprite( b ); b.pos = c; b.sprite.place( c ); }
			fk.set( b, null ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow.Trick t = b.known().get( q[2] ); ArrayList one = new ArrayList(); one.add( t ); fk.set( b, one ); f2.setBoolean( b, two ); b.HP = two ? b.HT / 2 - 5 : b.HT; fw.setInt( b, 0 ); fs.setInt( b, 0 ); fl.setInt( b, -1 ); fm.setInt( b, -1 );
			Field nr = t.getClass().getDeclaredField( "near" ), fr = t.getClass().getDeclaredField( "far" ); nr.setAccessible( true ); fr.setAccessible( true ); int want = Math.max( nr.getInt( t ), Math.min( fr.getInt( t ), 3 ) ); trName = String.format( "%02d", (trAt / 2) ) + t.name().toLowerCase() + (two ? "2" : ""); trBusy = true; trWait = trSeen = 0; trDmg = taken;
			int mid = 15 + 13 * l.width(); b.pos = mid; b.sprite.place( mid ); int best = -1; for (int c = 0; c < l.length(); c++) if (((com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel) l).inArena( c ) && l.passable[c] && Actor.findChar( c ) == null && l.distance( c, mid ) == want && (best == -1 || Random.Int( 3 ) == 0)) best = c; put( h, best % l.width(), best / l.width() ); h.rest( false ); h.next(); return true; }
		return false;
	}

	//마도사 마법의 속성 피해: 보통 적 / 항마의 강화 개체 / 같은 속성에 면역인 적
	int elS = 0, elI = 0; int[] elHp;
	void elemStep( Hero h ) throws Exception {
		slow = 0.5f; waitUntil = System.currentTimeMillis() + 900; elS++; int k = 0; lastReal = System.currentTimeMillis(); Mana m = Mana.of( h );
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School[] sc = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School.values(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell[] sp = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.values();
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (elS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (elS == ++k){ arena( h ); h.lvl = 30; h.updateHT( true ); h.HP = h.HT; bosses( m, 4 ); tome( h, 3 );
			Method st = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.class.getDeclaredMethod( "strike", Char.class, int.class, com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School.class ); st.setAccessible( true );
			Mob plain = put( new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Rat(), 0, -2, 90000, false ), anti = put( new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Rat(), 2, -2, 90000, false );
			Buff.affect( anti, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy.AntiMagic.class );
			Mob[] el = { put( new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental.FireElemental(), -2, -2, 90000, false ), put( new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental.FrostElemental(), -3, 0, 90000, false ), put( new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental.ShockElemental(), -2, 2, 90000, false ) };
			for (int i = -1; i < sc.length; i++){ com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School q = i < 0 ? null : sc[i]; String r = ""; int[] d = new int[5]; Mob[] all = { plain, anti, el[0], el[1], el[2] };
				for (int j = 0; j < 5; j++){ int b = all[j].HP; st.invoke( null, all[j], 100, q ); d[j] = b - all[j].HP; r += " " + d[j]; }
				com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage e = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.element( q );
				boolean ok = d[0] == 100 && d[1] == 50 && d[2] == (i == 0 ? 50 : 100) && d[3] == (i == 1 ? 50 : 100) && d[4] == (i == 2 ? 50 : 100);
				log( "ELEM " + (q == null ? "무색" : q.name()) + " " + e.title() + "(" + e.category().title() + ") 보통/항마/불/서리/번개 정령" + r + (ok ? "" : " 문제") ); }
			int b = anti.HP; anti.damage( 100, new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Archmage.RawMagic() ); int c = anti.HP; anti.damage( 100, new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile() ); log( "ELEM 항마에게 다른 마법(그대로 막혀야 함) " + (b - c) + " " + (c - anti.HP) ); return; }
		//진짜로 시전: 학파마다 첫 마법을 항마 개체에게
		if (elS == ++k){ if (elI > 0) sch( h, sc[elI - 1].sub ); clear( h, 0, 0 ); foes( h, 1, true, 5000 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); am[0].pos = at( 0, 0 ); am[1].pos = at( 1, 0 ); am[2].pos = at( -1, 0 ); for (Mob q : am) q.sprite.place( q.pos ); Buff.affect( am[0], com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy.AntiMagic.class ); Dungeon.observe(); m.fill();
			com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell s = sp[0]; if (elI > 0) for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell q : sp) if (q.school == sc[elI - 1] && q.order == 0) s = q;
			film( "e" + elI, 9 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, s ); if (s.aim != com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.SELF) GameScene.handleCell( am[0].pos ); waitUntil += 1800; return; }
		if (elS == ++k){ live = 0; log( "ELEM 시전 " + (elI == 0 ? "무색" : sc[elI - 1].name()) + " 항마 " + (5000 - am[0].HP) + " 옆 " + (5000 - am[1].HP) + " " + (5000 - am[2].HP) + (am[0].HP < 5000 ? "" : " 문제") ); if (++elI <= sc.length){ elS -= 2; } else elI = 0; return; }
		if (elS == ++k){ show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (elS == ++k){ snap( "spells" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( sp[2].icon( true ), sp[2].title(), sp[2].desc( h, 3 ) ) ); return; }
		if (elS == ++k){ snap( "desc" ); info( tome( h, 3 ) ); return; }
		if (elS == ++k){ snap( "tome" ); finishAll(); return; }
	}

	//별똥별을 이미 별이 뜬 자리에: 새 별이 가까운 빈 자리로 튕겨 나가 놓이는지 (12-27)
	int stS = 0, stI = 0, stC = 0; static final String MC = "com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast";
	String starsOf( Hero h, int from ) throws Exception {
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation c = h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation.class ); if (c == null) return "없음"; Field fc = c.getClass().getDeclaredField( "cells" ), fl = c.getClass().getDeclaredField( "life" ); fc.setAccessible( true ); fl.setAccessible( true ); ArrayList<?> cs = (ArrayList<?>) fc.get( c ), ls = (ArrayList<?>) fl.get( c ); String r = cs.size() + "개"; int w = Dungeon.level.width();
		for (int i = 0; i < cs.size(); i++){ int q = (Integer) cs.get( i ); r += " (" + (q % w - from % w) + "," + (q / w - from / w) + ")" + ls.get( i ) + "턴"; if (Dungeon.level.solid[q] || cs.indexOf( cs.get( i ) ) != i) r += "문제"; } return r + (cs.contains( from ) ? "" : " 문제: 맞은 자리에 별 없음"); }
	void starsStep( Hero h ) throws Exception {
		slow = 0.5f; waitUntil = System.currentTimeMillis() + 900; stS++; int k = 0; lastReal = System.currentTimeMillis(); Mana m = Mana.of( h ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell f = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.STARFALL;
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (stS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (stS == ++k){ arena( h ); h.lvl = 30; h.updateHT( true ); h.HP = h.HT; bosses( m, 4 ); sch( h, HeroSubClass.STAR_SCHOOL ); tome( h, 3 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); Dungeon.observe(); stC = at( 0, 0 ); return; }
		//빈 자리에 한 번, 같은 자리에 일곱 번 더 (다섯이 넘으면 가장 오래된 별이 사라짐)
		if (stS == ++k){ m.fill(); if (stI == 1 || stI == 2 || stI == 5) film( "hop" + stI, 14 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, f ); GameScene.handleCell( stC ); waitUntil += 1900; return; }
		if (stS == ++k){ live = 0; log( "STARS 같은 자리 " + (stI + 1) + "번째: " + starsOf( h, stC ) + " 차례=" + h.ready ); if (++stI < 8) stS -= 2; else stI = 0; return; }
		//별 위에 적이 서 있을 때, 그다음 벽으로 둘러싸인 자리
		if (stS == ++k){ foes( h, 1, true, 2000 ); am[0].pos = stC; am[0].sprite.place( stC ); am[1].pos = at( 2, 0 ); am[1].sprite.place( am[1].pos ); am[2].pos = at( -2, 0 ); am[2].sprite.place( am[2].pos ); Dungeon.observe(); hp0 = new int[]{ am[0].HP }; m.fill(); film( "foe", 14 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, f ); GameScene.handleCell( stC ); waitUntil += 1900; return; }
		if (stS == ++k){ live = 0; log( "STARS 적이 선 자리: 피해 " + (hp0[0] - am[0].HP) + " " + starsOf( h, stC ) + " 차례=" + h.ready );
			Method as = Class.forName( MC + "$Constellation" ).getDeclaredMethod( "aside", Hero.class, int.class ); as.setAccessible( true ); int bad = 0, none = 0, n = 0; int[] far = new int[4]; int w = Dungeon.level.width(); ArrayList<Integer> on = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.Constellation.of( h );
			for (int c = 0; c < Dungeon.level.length(); c++) if (!Dungeon.level.solid[c] && Dungeon.level.insideMap( c )) for (int i = 0; i < 6; i++){ int to = (Integer) as.invoke( null, h, c ); n++; if (to == -1){ none++; continue; } int d = Dungeon.level.distance( c, to ); far[Math.min( 3, d )]++; if (d < 1 || d > 3 || Dungeon.level.solid[to] || Dungeon.level.pit[to] || on.contains( to ) || Actor.findChar( to ) != null) bad++; }
			log( "STARS 층 전체 " + n + "번: 거리 1/2/3 = " + far[1] + "/" + far[2] + "/" + far[3] + " 자리 없음 " + none + " 잘못 놓인 것 " + bad + (bad > 0 ? " 문제" : "") );
			for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) if (x != 0 || y != 0) if (Actor.findChar( at( x, y ) ) == null){ com.shatteredpixel.shatteredpixeldungeon.levels.Level.set( at( x, y ), Terrain.STATUE ); GameScene.updateMap( at( x, y ) ); } Dungeon.level.buildFlagMaps(); for (int i = 0; i < 6; i++) if ((Integer) as.invoke( null, h, stC ) != -1) log( "STARS 막힌 자리인데 튕김 문제" ); m.fill(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, f ); GameScene.handleCell( stC ); waitUntil += 1900; return; }
		if (stS == ++k){ log( "STARS 막힌 자리: " + starsOf( h, stC ) + " 차례=" + h.ready ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( f.icon( true ), f.title(), f.desc( h, 3 ) ) ); return; }
		if (stS == ++k){ snap( "desc" ); log( "STARS 끝" ); finishAll(); }
	}
	void waterStep( Hero h ) throws Exception {
		slow = 0.5f; waitUntil = System.currentTimeMillis() + 900; waS++; int k = 0; lastReal = System.currentTimeMillis(); Mana m = Mana.of( h ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell[] sp = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.values(); int W0 = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.WATER_JET.ordinal();
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (waS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (waS == ++k){ arena( h ); h.lvl = 30; h.updateHT( true ); h.HP = h.HT; bosses( m, 4 ); sch( h, HeroSubClass.WATER_SCHOOL ); tome( h, 3 ); m.fill(); String q = ""; for (int i = W0; i < sp.length; i++) q += " " + sp[i].title() + "=" + sp[i].learned( h ) + "/" + sp[i].cost( h ); log( "WATER 익힌 마법" + q ); int c0 = sp[W0].cost( h ), c1 = sp[W0 + 7].cost( h ); com.shatteredpixel.shatteredpixeldungeon.levels.Level.set( h.pos, Terrain.WATER ); Dungeon.level.buildFlagMaps(); int d0 = sp[W0].cost( h ), d1 = sp[W0 + 7].cost( h ); all( h, 3 ); int e1 = sp[W0 + 7].cost( h ); all( h, 0 ); log( "WATER 마나 소모: 마른 땅 " + c0 + "/" + c1 + " → 물 위 " + d0 + "/" + d1 + " 특성 최대 " + e1 + (d0 < c0 && d1 < c1 ? "" : " 문제") ); return; }
		//마법 여덟
		if (waS == ++k){ com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell s = sp[W0 + waI]; dry(); foes( h, 1, true, 2000 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); int[][] P = { { 0, 0 }, { 1, 1 }, { -1, 1 } }; if (s.name().equals( "WATER_DRAGON" )) P = new int[][]{ { -2, 1 }, { 1, -1 }, { 3, 1 } }; if (s.name().equals( "MAELSTROM" )) P = new int[][]{ { 2, -1 }, { -2, 0 }, { 0, -2 } }; if (s.name().equals( "WATER_CLONE" )) P = new int[][]{ { 3, 0 }, { -3, 0 }, { 0, -3 } };
			for (int i = 0; i < 3; i++){ am[i].pos = at( P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); if (s.name().equals( "WATER_CLONE" )) am[i].state = am[i].HUNTING; } Dungeon.observe(); m.fill(); mana0 = m.current(); a0 = astate( h ); hp0 = new int[]{ am[0].HP, am[1].HP, am[2].HP }; if (s.name().equals( "CLEANSE" )){ Buff.affect( h, Poison.class ).set( 20 ); Buff.prolong( h, Weakness.class, 20 ); Buff.prolong( h, Cripple.class, 10 ); log( "WATER 정화 전" + buffsOf( h ) ); }
			film( "w" + waI, s.name().equals( "WATER_DRAGON" ) ? 16 : 11 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, s ); if (s.aim != com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.Aim.SELF) GameScene.handleCell( s.name().equals( "MAELSTROM" ) ? at( 0, 0 ) : s.name().equals( "WATER_CLONE" ) ? at( 0, 1 ) : am[0].pos ); waitUntil += 2600; waT = 0; return; }
		if (waS == ++k){ live = 0; com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell s = sp[W0 + waI]; String r = ""; for (int i = 0; i < 3; i++) r += " " + (hp0[i] - am[i].HP); log( "WATER " + s.title() + (waT > 0 ? " +" + waT + "턴" : "") + " 마나 " + (mana0 - m.current()) + " 피해" + r + " 물 " + wetCells() + "칸 " + (waT == 0 ? a0 + " → " : "") + astate( h ) + " 영웅" + buffsOf( h ) + " 차례=" + h.ready );
			if (s.name().equals( "WATER_CLONE" )){ String e = ""; for (int i = 0; i < 3; i++){ Field f = Mob.class.getDeclaredField( "enemy" ); f.setAccessible( true ); Object o = f.get( am[i] ); e += " " + (o == null ? "-" : o.getClass().getSimpleName()); } for (Mob q : Dungeon.level.mobs) if (q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts.WaterClone) e += " | 분신 " + q.HP + "/" + q.HT + " " + q.description().replace( "\n", " " ); log( "WATER 노리는 대상" + e ); }
			int more = s.name().equals( "MAELSTROM" ) ? 5 : s.name().equals( "WATER_CLONE" ) ? 11 : s.name().equals( "BUBBLE" ) ? 4 : 0;
			if (waT < more){ waT++; if (waT % 2 == 1) film( "w" + waI + "t" + waT, 5 ); h.rest( false ); waitUntil += 500; waS--; return; }
			if (++waI < 8) waS -= 2; else waI = 0; return; }
		//물방울 감옥을 다른 마법으로 터뜨리기, 보스에게
		if (waS == ++k){ dry(); foes( h, 1, true, 2000 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); am[0].pos = at( 0, 0 ); am[1].pos = at( 1, 0 ); am[2].pos = at( 3, 0 ); for (Mob q : am) q.sprite.place( q.pos ); Dungeon.observe(); m.fill(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.BUBBLE ); GameScene.handleCell( am[0].pos ); waitUntil += 1200; return; }
		if (waS == ++k){ log( "WATER 가둔 뒤 " + astate( h ) + " 마비=" + am[0].paralysed ); shot( "bubble", 1 ); film( "pop", 11 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, sp[0] ); GameScene.handleCell( am[0].pos ); waitUntil += 1500; return; }
		if (waS == ++k){ live = 0; log( "WATER 매직 미사일로 터뜨린 뒤 " + astate( h ) + " 마비=" + am[0].paralysed + (am[0].paralysed == 0 && am[1].HP < 2000 && am[2].HP == 2000 ? "" : " 문제") ); m.fill(); am[0].HP = 5; Buff.affect( am[0], com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts.Bubble.class ); am[0].damage( 50, h ); h.rest( false ); waitUntil += 900; return; }
		if (waS == ++k){ log( "WATER 갇힌 채 쓰러짐 " + astate( h ) ); return; }
		//저장: 분신·소용돌이·감옥이 있는 채로
		if (waS == ++k){ dry(); foes( h, 1, true, 2000 ); h.pos = at( 0, 3 ); h.sprite.place( h.pos ); am[0].pos = at( 0, -1 ); am[0].sprite.place( am[0].pos ); Dungeon.observe(); m.fill(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.MAELSTROM ); GameScene.handleCell( at( 0, 0 ) ); waitUntil += 900; return; }
		if (waS == ++k){ com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.use( h, com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.WATER_CLONE ); GameScene.handleCell( at( 3, 2 ) ); waitUntil += 900; return; }
		if (waS == ++k){ Buff.affect( am[0], com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts.Bubble.class ); log( "WATER 저장 전 영웅" + buffsOf( h ) + " 적" + buffsOf( am[0] ) + " 마비 " + am[0].paralysed ); Dungeon.saveAll(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); waitUntil += 4000; return; }
		if (waS == ++k){ String e = ""; for (Mob q : Dungeon.level.mobs) e += " " + q.getClass().getSimpleName() + buffsOf( q ) + "(마비 " + q.paralysed + ")"; log( "WATER 저장 뒤 영웅" + buffsOf( h ) + " 몹" + e ); shot( "reload", 1 ); h.rest( false ); waitUntil += 800; return; }
		if (waS == ++k){ am = null; dry(); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (waS == ++k){ snap( "spells" ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell q = sp[W0 + new int[]{ 4, 5, 7, 3 }[waI]]; show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( q.icon( true ), q.title(), q.desc( h, 3 ) ) ); return; }
		if (waS == ++k){ snap( "desc" + waI ); if (++waI < 4){ waS -= 2; return; } waI = 0; show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.MAGE, HeroSubClass.WATER_SCHOOL ) ); return; }
		if (waS == ++k){ snap( "sub" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools( new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire(), h ) ); return; }
		if (waS == ++k){ snap( "schools" ); pages( h, HeroClass.MAGE, "", 2 ); return; }
		if (waS == ++k){ shot( "about_sub", 1 ); coinFits( "보조 직업" ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane q = scroll( top() ); if (q != null) q.scrollTo( 0, q.content().height() - q.height() ); return; }
		if (waS == ++k){ shot( "about_sub", 2 ); closeAll(); Messages.setup( Languages.ENGLISH ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells( tome( h, 3 ), h, false ) ); return; }
		if (waS == ++k){ snap( "en_spells" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools( new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire(), h ) ); return; }
		if (waS == ++k){ snap( "en_schools" ); Messages.setup( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (waS == ++k){ show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools( new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire(), h ) ); return; }
		if (waS == ++k){ snap( "land_schools" ); finishAll(); return; }
	}
	//기사단장 (12-26): 무기마다 날이 휘두르는 쪽을 보는지, 서부 쌍검술(손 고르기·번갈아 때리기·쌍격·기술 셋·특성·저장), 에너지 음료
	int twS = 0, twI = 0; long twH = 0; float twT = 0;
	static final Class[] TWW = { Hwando.class, Scimitar.class, Greataxe.class, WarScythe.class, HorseCleaver.class, Pyeongon.class };
	static final int[][] TWD = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } };
	float clock( Hero h ) throws Exception { return Actor.now() + h.cooldown(); }
	void twinStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; twS++; int k = 0; lastReal = System.currentTimeMillis(); Swordsmanship s = Swordsmanship.of( h ); com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon rw = h.belongings.weapon, lw = h.belongings.secondWep;
		if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (twS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (twS == ++k){ arena( h ); h.lvl = 20; h.updateHT( true ); h.HP = h.HT; foes( h, 1, false, 100000 ); h.pos = at( 0, 0 ); h.sprite.place( h.pos ); return; }
		//환도는 네 방향으로 내려베기·올려베기, 나머지 무기는 좌우로
		if (twS == ++k){ slow = 0.22f; int wi = twI < 8 ? 0 : 1 + (twI - 8) / 2, d = twI < 8 ? twI / 2 : (twI - 8) % 2, st = twI < 8 ? twI % 2 : 0; MeleeWeapon w = (MeleeWeapon) Reflection.newInstance( TWW[wi] ); w.identify(); h.belongings.weapon = w; am[0].pos = at( TWD[d][0], TWD[d][1] ); am[0].sprite.place( am[0].pos ); h.sprite.turnTo( h.pos, am[0].pos ); film( "dir" + (twI < 10 ? "0" : "") + twI, 6 ); com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX.north( h, am[0].sprite, st, 1f, false ); waitUntil += 1200; return; }
		if (twS == ++k){ live = 0; if (++twI < 18) twS -= 2; else twI = 0; return; }
		//유파마다 환도로 (왼쪽 적)
		if (twS == ++k){ h.belongings.weapon = new Hwando(); h.belongings.weapon.identify(); am[0].pos = at( -1, 0 ); am[0].sprite.place( am[0].pos ); film( "sty" + twI, 7 ); com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX.attack( h, am[0].sprite, new com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle[]{ com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle.SOUTH, com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle.EAST, com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle.ROYAL }[twI], 0, 3, true ); waitUntil += 1500; return; }
		if (twS == ++k){ live = 0; slow = 0.5f; if (++twI < 3) twS -= 2; else twI = 0; return; }
		//서부 쌍검술: 손 고르기 창
		if (twS == ++k){ sch( h, HeroSubClass.TWIN_BLADES ); Longsword w = new Longsword(); w.level( 4 ); w.identify(); h.belongings.weapon = w; Hwando v = new Hwando(); v.identify(); v.collect(); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (twS == ++k){ snap( "onehand" ); h.belongings.getItem( Hwando.class ).execute( h, "EQUIP" ); return; }
		if (twS == ++k){ shot( "which", 1 ); coinFits( "손 고르기" ); tap( "왼손" ); waitUntil += 1500; return; }
		if (twS == ++k){ log( "TWIN 오른손 " + rw + " 왼손 " + lw + " 양손=" + s.twin() + (lw instanceof Hwando ? "" : " 문제: 왼손에 안 들림") ); int a = ((MeleeWeapon) lw).buffedLvl(), b = ((MeleeWeapon) rw).buffedLvl(); String q = ""; for (int p = 1; p <= 3; p++){ all( h, p ); q += " " + ((MeleeWeapon) lw).buffedLvl(); } log( "TWIN 강화 따라가기: 오른손 " + b + " 왼손 " + a + " 특성 1~3" + q + " 배율 " + com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon.Enchantment.genericProcChanceMultiplier( h ) ); all( h, 0 ); log( "TWIN 특성 " + talents( h ) + " 배율 " + com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon.Enchantment.genericProcChanceMultiplier( h ) + " 던지기 거리 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.BLADE_THROW.range( h ) );
			foes( h, 1, false, 100000 ); h.pos = at( 0, 0 ); h.sprite.place( h.pos ); am[0].pos = at( 1, 0 ); am[0].sprite.place( am[0].pos ); Dungeon.observe(); s.setBeat( 0 ); s.spendMomentum( 9 ); return; }
		//평타 여섯 번: 오른손 → 왼손 → 쌍격
		if (twS == ++k){ if (twI == 3){ am[0].pos = at( -1, 0 ); am[0].sprite.place( am[0].pos ); } twH = am[0].HP; twT = clock( h ); log( "TWIN 때리기 전 " + twI + " 박자 " + s.beat() + " 휘두를 무기 " + h.belongings.attackingWeapon() ); film( "beat" + twI, 8 ); h.handle( am[0].pos ); h.next(); waitUntil += 1500; return; }
		if (twS == ++k){ live = 0; log( "TWIN 때린 뒤 " + twI + " 피해 " + (twH - am[0].HP) + " 걸린 시간 " + (clock( h ) - twT) + " 박자 " + s.beat() + " 기세 " + s.momentum() + (twI > 0 && s.beat() != twI % 3 ? " 문제: 박자" : "") ); if (++twI < 6) twS -= 2; else twI = 0; return; }
		//느린 왼손: 쌍격은 느린 쪽에 맞춤. 쉬면 오른손부터. 튕기면 쌍격
		if (twS == ++k){ Gloves g = new Gloves(); g.identify(); h.belongings.weapon = g; s.setBeat( 2 ); twT = clock( h ); h.handle( am[0].pos ); h.next(); waitUntil += 1200; return; }
		if (twS == ++k){ log( "TWIN 빠른 오른손+보통 왼손 쌍격 시간 " + (clock( h ) - twT) + " (장갑 " + rw.delayFactor( h ) + " 환도 " + lw.delayFactor( h ) + ")" ); Longsword w = new Longsword(); w.level( 4 ); w.identify(); h.belongings.weapon = w; s.setBeat( 1 ); int t = 0; while (s.beat() != 0 && t < 20){ s.act(); t++; } now( s ); log( "TWIN 쉬면 " + t + "턴 뒤 오른손부터" ); if (!s.guarding()) s.swap(); s.fillFocus(); am[0].attack( h, 1, 0, 1 ); log( "TWIN 튕긴 뒤 박자 " + s.beat() + (s.beat() == 2 ? "" : " 문제") ); s.swap();
			double x = 0, y = 0; for (int i = 0; i < 400; i++){ h.belongings.offhand = false; long b = am[0].HP; h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); x += b - am[0].HP; h.belongings.offhand = true; b = am[0].HP; h.attack( am[0], 1, 0, Char.INFINITE_ACCURACY ); y += b - am[0].HP; } s.setBeat( 0 ); s.syncHand(); log( "TWIN 평균 피해 오른손 " + x / 400 + " 왼손 " + y / 400 ); return; }
		//기술 셋: 특성 없이 → 최대
		if (twS == ++k){ all( h, twI >= 3 ? 3 : 0 ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt a = com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.values()[12 + twI % 3]; foes( h, 1, true, 3000 ); h.pos = at( twI >= 3 ? 3 : -3, 0 ); h.sprite.place( h.pos ); int g = twI >= 3 ? -1 : 1; int[][] P = twI % 3 == 1 ? new int[][]{ { 5, 0 }, { 2, 0 }, { 3, 1 } } : new int[][]{ { 1, 0 }, { 1, 1 }, { -1, 1 } }; for (int i = 0; i < 3; i++){ am[i].pos = at( (twI >= 3 ? 3 : -3) + g * P[i][0], P[i][1] ); am[i].sprite.place( am[i].pos ); } Dungeon.observe(); s.gainMomentum( 9 ); s.setBeat( twI % 2 ); hp0 = new int[]{ am[0].HP, am[1].HP, am[2].HP }; mana0 = s.momentum(); twT = clock( h ); film( "art" + twI, twI % 3 == 1 ? 12 : 9 ); a.use( h ); if (h.ready) GameScene.handleCell( am[0].pos ); waitUntil += 2600; return; }
		if (twS == ++k){ live = 0; log( "TWIN 기술 " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt.values()[12 + twI % 3].title() + (twI >= 3 ? " 특성 최대" : "") + " 기세 " + mana0 + "→" + s.momentum() + " 피해 " + (hp0[0] - am[0].HP) + " " + (hp0[1] - am[1].HP) + " " + (hp0[2] - am[2].HP) + " 시간 " + (clock( h ) - twT) + " → " + astate( h ) + " 차례=" + h.ready + " 왼손 차례=" + h.belongings.offhand + "/" + s.beat() + (h.belongings.offhand == (s.beat() == 1) ? "" : " 문제") ); if (++twI < 6) twS -= 2; else twI = 0; return; }
		//창: 손 칸, 바꿔 들기, 설명, 가방, 무기 설명
		if (twS == ++k){ all( h, 0 ); s.gainMomentum( 9 ); s.setBeat( 1 ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (twS == ++k){ shot( "arts", 1 ); coinFits( "쌍검술 창" ); tap( "왼손" ); return; }
		if (twS == ++k){ log( "TWIN 바꿔 든 뒤 오른손 " + rw + " 왼손 " + lw + (rw instanceof Hwando ? "" : " 문제") ); snap( "swapped" ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( new com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon( s.actionIcon() ), s.name(), s.desc() ) ); return; }
		if (twS == ++k){ snap( "desc" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (twS == ++k){ snap( "bag" ); shot( "hud", 1 ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero(); show( w ); ((com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed) w).select( 1 ); return; }
		if (twS == ++k){ snap( "talents" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoSubclass( HeroClass.WARRIOR, HeroSubClass.TWIN_BLADES ) ); return; }
		if (twS == ++k){ snap( "sub" ); pages( h, HeroClass.WARRIOR, "", 2 ); return; }
		//저장하고 다시 불러오기 → 다른 전직으로 바꾸면 왼손 무기는 가방으로
		if (twS == ++k){ snap( "about_sub" ); s.setBeat( 1 ); log( "TWIN 저장 전 " + h.belongings.weapon + " / " + h.belongings.secondWep + " 박자 " + s.beat() ); Dungeon.saveAll(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); waitUntil += 4000; return; }
		if (twS == ++k){ log( "TWIN 저장 뒤 " + rw + " / " + lw + " 박자 " + s.beat() + " 휘두를 무기 " + h.belongings.attackingWeapon() + (h.belongings.attackingWeapon() == lw && lw != null ? "" : " 문제") ); Dungeon.experiment = true; com.shatteredpixel.shatteredpixeldungeon.actors.hero.DevSubclass.change( h, HeroSubClass.EAST_IAI ); Dungeon.experiment = false; log( "TWIN 전직 바꾼 뒤 왼손 " + h.belongings.secondWep + " 가방에 " + h.belongings.backpack.items + " 왼손 차례=" + h.belongings.offhand + (h.belongings.secondWep == null && !h.belongings.offhand ? "" : " 문제") );
			com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink e = new com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink(); Bundle b = new Bundle(); b.put( "x", e ); b.put( "y", new com.shatteredpixel.shatteredpixeldungeon.actors.buffs.EnergyRush() ); String j = b.toString().replace( "food.EnergyDrink", "food.Bonster" ).replace( "buffs.EnergyRush", "buffs.BonsterRush" ); Bundle b2 = Bundle.read( new java.io.ByteArrayInputStream( j.getBytes( "UTF-8" ) ) ); log( "DRINK 예전 저장: " + b2.get( "x" ) + " " + b2.get( "y" ) + (b2.get( "x" ) == null || b2.get( "y" ) == null ? " 문제 " + j : "") ); e.collect(); info( e ); return; }
		if (twS == ++k){ snap( "drink" ); Item e = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink.class ); e.execute( h, "EAT" ); waitUntil += 2500; return; }
		if (twS == ++k){ h.rest( false ); waitUntil += 600; return; }
		if (twS == ++k){ String r = ""; for (Buff b : h.buffs()) if (b instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.EnergyRush) r = b.name() + " / " + b.desc().replace( "\n", " " ); log( "DRINK 마신 뒤: " + r + (r.isEmpty() ? " 문제" : "") ); shot( "drank", 1 ); return; }
		//탈 고르기 창 (넷)
		if (twS == ++k){ sch( h, HeroSubClass.NONE ); TengusMask tm = new TengusMask(); tm.collect(); tm.execute( h, "WEAR" ); return; }
		if (twS == ++k){ snap( "mask" ); Messages.setup( Languages.ENGLISH ); sch( h, HeroSubClass.TWIN_BLADES ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (twS == ++k){ snap( "en_arts" ); Messages.setup( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (twS == ++k){ show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts( s, h ) ); return; }
		if (twS == ++k){ snap( "land_arts" ); finishAll(); return; }
	}
	//유물수집가의 유물 고유 능력(powers), 테이머·소환사 갑옷 능력(arts4)
	int pw = 0, pi = 0, restLeft = 0, pBad = 0; String pw0 = "";
	static final Class[] RELICS = { com.shatteredpixel.shatteredpixeldungeon.items.artifacts.MasterThievesArmband.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HornOfPlenty.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.EtherealChains.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SandalsOfNature.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TalismanOfForesight.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TimekeepersHourglass.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.UnstableSpellbook.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.AlchemistsToolkit.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SkeletonKey.class };
	com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact worn;
	com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact wear( Hero h, Class c, int lvl, int charge ) throws Exception {
		if (h.belongings.artifact != null) h.belongings.artifact.doUnequip( h, false, false ); h.belongings.artifact = null;
		worn = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) Reflection.newInstance( c ); for (int i = 0; i < lvl; i++) worn.upgrade(); worn.cursed = false; worn.identify(); h.belongings.artifact = worn; worn.activate( h ); charge( charge ); return worn;
	}
	Field cf() throws Exception { Field f = com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact.class.getDeclaredField( "charge" ); f.setAccessible( true ); return f; }
	void charge( int n ) throws Exception { if (n >= 0) cf().setInt( worn, n ); }
	int charge() throws Exception { return cf().getInt( worn ); }
	String xy( int c ){ return (c % Dungeon.level.width() - ox) + "," + (c / Dungeon.level.width() - oy); }
	void check( boolean ok, String what ){ if (!ok) pBad++; log( "CHECK " + (ok ? "좋음 " : "문제 ") + what ); }
	void opt( int i ) throws Exception { Window w = top(); if (w == null){ check( false, "고르는 창이 없음" ); return; } w.hide(); for (Class c = w.getClass(); c != null; c = c.getSuperclass()) try { Method m = c.getDeclaredMethod( "onSelect", int.class ); m.setAccessible( true ); m.invoke( w, i ); return; } catch (NoSuchMethodException e){} }
	Mob near;
	Mob put( Mob m, int x, int y, int hp, boolean hunt ){ m.pos = at( x, y ); m.HT = m.HP = hp; m.defenseSkill = 0; m.state = hunt ? m.HUNTING : m.PASSIVE; GameScene.add( m ); if (hunt) m.aggro( Dungeon.hero ); return m; }
	void clear( Hero h, int x, int y ){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } am = new Mob[0];
		for (com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob b : Dungeon.level.blobs.values()) b.fullyClear();
		h.pos = at( x, y ); h.sprite.place( h.pos ); h.sprite.idle(); h.HP = h.HT; Dungeon.level.buildFlagMaps(); Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( at( 0, 0 ) % Dungeon.level.width() * 16 + 8, at( 0, 0 ) / Dungeon.level.width() * 16 + 8 );
	}
	void tile( int x, int y, int t ){ Level.set( at( x, y ), t ); GameScene.updateMap( at( x, y ) ); }
	String all(){ String r = ""; for (Mob m : Dungeon.level.mobs) r += " | " + m.name() + "(" + m.alignment.name().charAt( 0 ) + ") " + m.HP + "/" + m.HT + "@" + xy( m.pos ) + (m.state == m.SLEEPING ? " 잠" : m.state == m.HUNTING ? " 쫓음" : "") + buffsOf( m ); return r; }
	Mob find( Class c ){ for (Mob m : Dungeon.level.mobs) if (c.isInstance( m )) return m; return null; }
	boolean resting( Hero h ){ if (restLeft <= 0) return false; restLeft--; waitUntil = System.currentTimeMillis() + 120; h.rest( false ); h.next(); return true; }
	void reload(){ Dungeon.level.locked = false; try { Dungeon.saveAll(); } catch (Exception e){ check( false, "저장 " + e ); } InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); waitUntil += 4500; }
	//한 수 앞·멈춘 자리·삼키는 뿔 (12-26 오후에 바꾼 셋)
	ArrayList<Foretold> omen = new ArrayList<>(); int omHP, omOK, omNo, omHit, omMiss, omMove; String omBad = "";
	void omenRead( Hero h ){ omen = Foretold.look( h ); omHP = h.HP; }
	//지난 턴에 본 것이 그대로 일어났는지
	void omenCheck( Hero h, boolean alone ){
		for (Foretold f : omen){
			if (!f.mob.isAlive()) continue;
			boolean ok = true;
			if (f.cell != -1){ omMove++; ok = f.mob.pos == f.cell; }
			if (alone && f.blow != Foretold.NONE){ boolean hit = h.HP < omHP; if (f.blow == Foretold.HIT) omHit++; else omMiss++; ok = ok && hit == (f.blow == Foretold.HIT); }
			if (ok) omOK++; else { omNo++; if (omBad.length() < 500) omBad += " " + f.mob.name() + "@" + xy( f.mob.pos ) + " 본 칸 " + (f.cell == -1 ? "-" : xy( f.cell )) + " 결과 " + f.blow + " 체력 " + omHP + "→" + h.HP; }
		}
	}
	String omenSay(){ String r = ""; for (Foretold f : omen) r += " | " + f.mob.name() + "@" + xy( f.mob.pos ) + (f.cell == -1 ? "" : "→" + xy( f.cell )) + (f.blow == Foretold.HIT ? " 맞음" : f.blow == Foretold.MISS ? " 빗나감" : ""); return r; }
	//마도사의 마나 물약: 한 판을 층마다 실제로 만들어 셈, 마시기, 창
	int mpS = 0, mpI = 0;
	int manaPots( Level q ) throws Exception { int n = 0; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap z : q.heaps.valueList()) for (Item i : z.items) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion) n += i.quantity(); for (Mob m : q.mobs) if (m instanceof Mimic && ((Mimic) m).items != null) for (Item i : ((Mimic) m).items) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion) n += i.quantity(); return n; }
	void manaPotStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; lastReal = System.currentTimeMillis(); mpS++; int k = 0; slow = 0.6f; Mana m = Mana.of( h ); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (mpS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (mpS == ++k){ arena( h ); com.watabou.noosa.Camera.main.zoom( 5 ); h.lvl = 12; h.updateHT( true ); h.HP = h.HT; m.fill(); new com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion().quantity( 3 ).collect(); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).execute( h, "DRINK" ); check( h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).quantity() == 3, "마나 물약: 가득 차 있으면 마시지 않음 " + m.current() + "/" + m.max() ); return; }
		if (mpS == ++k){ m.drain( 999 ); log( "POT 마시기 전 " + m.current() + "/" + m.max() ); film( "drink", 9 ); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).execute( h, "DRINK" ); waitUntil += 1200; return; }
		if (mpS == ++k){ live = 0; Item q = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ); check( m.current() == m.max() && q.quantity() == 2, "마나 물약: 마시면 가득 " + m.current() + "/" + m.max() + " 남은 물약 " + q.quantity() + " 값 " + new com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion().value() + " 이름 " + q.name() ); Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost.class, 3 ); check( q.quantity() == 2 && h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ) != null, "마나 물약: 얼어도 깨지지 않음" ); Buff.detach( h, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost.class ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, q ) ); return; }
		if (mpS == ++k){ snap( "info" ); Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion(), at( 1, 0 ) ).sprite.drop(); new com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion().cast( h, at( -2, 0 ) ); waitUntil += 900; return; }
		if (mpS == ++k){ shot( "floor", 1 ); Mana was = m; h.remove( m ); int n = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).quantity(); h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).execute( h, "DRINK" ); check( h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).quantity() == n, "마나 물약: 마나가 없는 영웅은 마시지 않음" ); was.attachTo( h ); pages( h, HeroClass.MAGE, "", 0 ); return; }
		if (mpS == ++k){ shot( "about", 1 ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane q = scroll( top() ); if (q != null) q.scrollTo( 0, q.content().height() - q.height() ); return; }
		if (mpS == ++k){ shot( "about", 2 ); closeAll(); Dungeon.saveAll(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); waitUntil += 4000; return; }
		if (mpS == ++k){ check( h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class ).quantity() == 2, "마나 물약: 불러오기" ); return; }
		if (mpS == ++k){ log( "POT 이 층 " + manaPots( Dungeon.level ) + "개, 지금까지 " + Dungeon.LimitedDrops.MANA_POTIONS.count );
			int d0 = Dungeon.depth, c0 = Dungeon.challenges, hp = h.pos; Level keep = Dungeon.level; Object lv = Game.scene(); long s0 = Dungeon.seed; scene( null );
			for (int t = 0; t < 6; t++){ Dungeon.challenges = t == 3 ? Challenges.INVERTED_DUNGEON : 0; h.another = t != 5; Dungeon.LimitedDrops.reset(); Dungeon.seed = 9100 + t * 71; String r = "", err = ""; int sum = 0, set = 0; boolean ok = true;
				for (int d = t == 4 ? 13 : 1; d <= 29; d++){ if (d % 5 == 0){ if (d <= 25) r += " |"; if (t != 4 && t != 5 && set != 1) ok = false; set = 0; continue; } try { Dungeon.depth = d; Dungeon.level = null; h.pos = 0; Level q = Dungeon.newLevel(); Dungeon.level = q; int n = manaPots( q ); r += " " + n; set += n; sum += n; } catch (Throwable e){ err += " !" + d + " " + e + " " + e.getStackTrace()[0]; } }
				if (t != 4 && t != 5 && set != 1) ok = false; if (t == 5) ok = sum == 0; if (t == 4) ok = sum == 6;
				check( ok && err.isEmpty(), "마나 물약: " + (t < 3 ? "보통 판 " + t : t == 3 ? "뒤집힌 던전" : t == 4 ? "13층까지 온 예전 저장" : "마도사 아님") + " 모두 " + sum + " /" + r + err ); }
			h.another = true; Dungeon.LimitedDrops.reset(); Dungeon.seed = s0; Dungeon.depth = d0; Dungeon.challenges = c0; Dungeon.level = keep; h.pos = hp; PathFinder.setMapSize( keep.width(), keep.height() ); scene( lv ); log( "POT 문제 " + pBad ); finishAll(); return; }   //층을 만들면 Actor가 비워지므로 맨 끝에
	}
	//인도자의 랜턴
	static final Class LANTERN = com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern.class;
	int laI = 0, laHP = 0; Mob laM;
	com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern.Glow glow( Hero h ){ return h.buff( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern.Glow.class ); }
	String lamp( Hero h ) throws Exception { Field o = LANTERN.getDeclaredField( "oil" ); o.setAccessible( true ); return "충전 " + worn.status() + " 남긴 빛 " + o.getInt( worn ) + " 경험 " + xp() + " 강화 " + worn.level() + (glow( h ) == null ? " 꺼짐" : " 켜짐 " + glow( h ).iconTextDisplay()) + " 시야 " + h.viewDistance + " 그림 " + (worn.image() == com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.ARTIFACT_LANTERN_LIT ? "켜짐" : "꺼짐"); }
	int xp() throws Exception { Field x = com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact.class.getDeclaredField( "exp" ); x.setAccessible( true ); return x.getInt( worn ); }
	int found(){ int n = 0; for (int i = 0; i < Dungeon.level.length(); i++) if (Dungeon.level.visited[i] || Dungeon.level.mapped[i]) n++; return n; }
	Mob laFoe( int i ){ return i == 0 ? new Shaman.RedShaman() : i == 1 ? new Warlock() : i == 2 ? new Elemental.FireElemental() : i == 3 ? new Elemental.FrostElemental() : i == 4 ? new Elemental.ShockElemental() : i == 5 ? new RuneSentinel() : new DM100(); }
	void lanternStep( Hero h ) throws Exception {
		lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (resting( h )) return;
		waitUntil = System.currentTimeMillis() + 900; pw++; int k = 0; slow = 0.6f;
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (pw == ++k){ for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.lvl = 8; h.updateHT( true ); h.HP = h.HT = 5000; Bundle b = new Bundle(); com.shatteredpixel.shatteredpixeldungeon.items.Generator.storeInBundle( b ); float[] was = b.getFloatArray( "artifact_probs" ), old = Arrays.copyOf( was, 13 ); old[4] = 0; b.put( "artifact_probs", old ); com.shatteredpixel.shatteredpixeldungeon.items.Generator.restoreFromBundle( b );
			float[] now = com.shatteredpixel.shatteredpixeldungeon.items.Generator.Category.ARTIFACT.probs; check( now.length == 14 && now[13] == 1 && now[4] == 0 && now[2] == 0 && now[5] == 0, "랜턴: 예전 저장의 유물 표 " + Arrays.toString( now ) + " 지금 저장 " + was.length + " 도감 " + com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.ARTIFACTS.items().contains( LANTERN ) );
			wear( h, LANTERN, 0, 3 ); com.watabou.noosa.Camera.main.zoom( 3 ); Arrays.fill( Dungeon.level.visited, false ); Arrays.fill( Dungeon.level.mapped, false ); Dungeon.observe(); GameScene.updateFog(); laI = found(); log( "LAMP 밝히기 전 " + lamp( h ) + " 기본 동작 " + worn.defaultAction() + " 찾은 칸 " + laI + " 계단 앎 " + (Dungeon.level.visited[Dungeon.level.exit()] || Dungeon.level.mapped[Dungeon.level.exit()]) ); film( "guide", 14 ); worn.execute( h, "LIGHT" ); waitUntil += 3000; return; }
		//길잡이 불씨
		if (pw == ++k){ live = 0; log( "LAMP 밝힌 뒤 " + lamp( h ) + " 기본 동작 " + worn.defaultAction() + " 찾은 칸 " + laI + " → " + found() ); check( glow( h ) != null && charge() == 2 && found() > laI + 5 && worn.defaultAction().equals( "SNUFF" ), "랜턴: 밝히고 불씨가 길을 밝힘" ); laI = found(); restLeft = 32; return; }
		if (pw == ++k){ log( "LAMP 32턴 뒤 " + lamp( h ) + " 찾은 칸 " + laI + " → " + found() ); check( charge() == 1, "랜턴: 30턴마다 충전량 1" ); shot( "map", 1 ); String r = ""; int e = Dungeon.level.exit(); for (int i = 0; i < 6; i++){ int a = found(); com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.guide( h ); r += " " + a + "→" + found() + (Dungeon.level.visited[e] || Dungeon.level.mapped[e] ? "(계단 앎)" : ""); } log( "LAMP 불씨 여섯 번" + r ); int hid = 0; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap q : Dungeon.level.heaps.valueList()) if (!Dungeon.level.visited[q.pos] && !Dungeon.level.mapped[q.pos]) hid++; log( "LAMP 아직 못 본 물건 더미 " + hid + "/" + Dungeon.level.heaps.size ); waitUntil += 3500; return; }
		if (pw == ++k){ shot( "map", 2 ); worn.execute( h, "SNUFF" ); check( glow( h ) == null, "랜턴: 끄기" ); log( "LAMP 끈 뒤 " + lamp( h ) ); return; }
		if (pw == ++k){ int c = charge(); worn.execute( h, "LIGHT" ); check( glow( h ) != null && charge() == c, "랜턴: 남은 빛으로 다시 밝히면 충전량이 줄지 않음 " + lamp( h ) ); return; }
		//근접 공격: 확률과 피해
		if (pw == ++k){ arena( h ); Dungeon.level.transitions.clear(); clear( h, 0, 0 ); com.watabou.noosa.Camera.main.zoom( 5 ); h.belongings.armor = null; h.HP = h.HT = 1000000; laM = put( new Gnoll(), 1, 0, 5000, false ); String r = "";
			for (int lit = 0; lit < 2; lit++) for (int lv = 0; lv <= 10; lv += 5){ if (glow( h ) != null) glow( h ).detach(); wear( h, LANTERN, lv, 3 ); if (lit == 1) Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern.Glow.class ); int n = 4000, blind = 0; h.HP = h.HT; Field xf = com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact.class.getDeclaredField( "exp" ); xf.setAccessible( true ); xf.setInt( worn, -9999999 ); for (int i = 0; i < n; i++){ laM.attack( h, 20, 0, Char.INFINITE_ACCURACY ); if (laM.buff( Blindness.class ) != null){ blind++; if (i == 0 || blind == 1) r += " (실명 " + Math.round( laM.buff( Blindness.class ).cooldown() ) + "턴)"; laM.buff( Blindness.class ).detach(); } } r += " +" + lv + (lit == 1 ? "켜짐" : "꺼짐") + " 실명 " + blind * 100 / n + "% 맞은 평균 " + (h.HT - h.HP) / (float) n + " 강화 뒤 " + worn.level(); }
			log( "LAMP 근접" + r ); clear( h, 0, 0 ); h.HP = h.HT = 5000; glow( h ).detach(); wear( h, LANTERN, 3, 4 ); log( "LAMP " + lamp( h ) ); laI = 0; return; }
		//날아오는 마법: 꺼짐과 켜짐
		if (pw == ++k){ int f = laI / 2; boolean on = laI % 2 == 1; clear( h, 0, 2 ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE) b.detach(); if (glow( h ) != null) glow( h ).detach(); if (on){ charge( 4 ); worn.execute( h, "LIGHT" ); } laM = put( laFoe( f ), 0, -2, 5000, true ); laM.HP = 5000; Dungeon.observe(); if (laM instanceof Elemental){ Field q = Elemental.class.getDeclaredField( "rangedCooldown" ); q.setAccessible( true ); q.setInt( laM, -1 ); } h.HP = h.HT; waitUntil += 600; return; }
		if (pw == ++k){ boolean on = laI % 2 == 1; laM.rooted = true; laHP = h.HP; if (on) film( "ward" + laI / 2, 7 ); String o = ""; for (Foretold q : Foretold.look( h )) o += q.blow == Foretold.HIT ? " 맞음" : q.blow == Foretold.MISS ? " 빗나감" : " 없음"; pw0 = o; h.rest( false ); h.next(); waitUntil += 900; return; }
		if (pw == ++k){ live = 0; int f = laI / 2; boolean on = laI % 2 == 1; restLeft = 0; for (int i = 0; i < 0; i++); log( "LAMP 마법 " + laM.name() + (on ? " 켜짐" : " 꺼짐") + " 체력 " + laHP + "→" + h.HP + " 예지" + pw0 + " 해로운 효과" + buffsOf( h ) + " 적@" + xy( laM.pos ) + " 경험 " + xp() ); boolean bad = h.HP < laHP; for (Buff b : h.buffs()) if (b.type == Buff.buffType.NEGATIVE) bad = true; if (on) check( bad == (f == 6) || (f == 6), "랜턴: " + laM.name() + (f == 6 ? "의 번개는 막지 못함" : "의 마법을 막음") ); if (++laI < 14) pw -= 3; return; }
		//횃불과 함께, 저장·불러오기
		if (pw == ++k){ clear( h, 0, 0 ); if (glow( h ) != null) glow( h ).detach(); int base = Dungeon.level.viewDistance; Dungeon.level.viewDistance = 2; h.viewDistance = 2; charge( 4 ); worn.execute( h, "LIGHT" ); int a = h.viewDistance; Buff.affect( h, Light.class, 50 ); glow( h ).detach(); int b = h.viewDistance; boolean lb = lit( h ); Buff.affect( h, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern.Glow.class ); h.buff( Light.class ).detach(); int c = h.viewDistance; boolean lc = lit( h ); glow( h ).detach(); int d = h.viewDistance; check( a == 6 && b == 6 && c == 6 && d == 2, "랜턴: 어두운 층의 시야 켜짐 " + a + " 횃불만 " + b + " 랜턴만 " + c + " 둘 다 꺼짐 " + d + " 빛무리 " + lb + lc + lit( h ) ); Dungeon.level.viewDistance = base; h.viewDistance = base; return; }
		if (pw == ++k){ charge( 4 ); worn.execute( h, "LIGHT" ); restLeft = 4; return; }
		if (pw == ++k){ pw0 = lamp( h ); reload(); return; }
		if (pw == ++k){ worn = h.belongings.artifact; check( lamp( h ).equals( pw0 ), "랜턴: 불러오기 " + pw0 + " / " + lamp( h ) ); shot( "loaded", 1 ); worn.doUnequip( h, true, true ); log( "LAMP 벗은 뒤 " + lamp( h ) ); check( glow( h ) == null, "랜턴: 벗으면 꺼짐" ); waitUntil += 900; return; }
		if (pw == ++k){ check( !lit( h ), "랜턴: 꺼진 뒤 빛무리도 사라짐" ); return; }
		//다 닳으면 꺼지고, 꺼진 동안 다시 찬다
		if (pw == ++k){ clear( h, 0, 0 ); h.belongings.artifact = null; wear( h, LANTERN, 0, 1 ); worn.execute( h, "LIGHT" ); restLeft = 33; return; }
		if (pw == ++k){ check( glow( h ) == null && charge() == 0, "랜턴: 다 닳으면 꺼짐 " + lamp( h ) ); restLeft = 64; return; }
		if (pw == ++k){ check( charge() == 1, "랜턴: 60턴쯤 뒤 충전 " + lamp( h ) ); worn.charge( h, 10 ); log( "LAMP 재충전 효과 뒤 " + lamp( h ) );
			//저주
			wear( h, LANTERN, 0, 3 ); worn.cursed = true; int n = 0; Field pf = com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact.class.getDeclaredField( "passiveBuff" ); pf.setAccessible( true ); Buff pb = (Buff) pf.get( worn ); for (int i = 0; i < 5000; i++){ pb.act(); if (h.buff( Blindness.class ) != null){ n++; h.buff( Blindness.class ).detach(); } } worn.execute( h, "LIGHT" ); check( n > 25 && n < 90 && glow( h ) == null, "랜턴: 저주는 5000턴에 실명 " + n + "번, 밝힐 수 없음" ); info( worn ); return; }
		//삼위일체
		if (pw == ++k){ snap( "cursed" ); h.belongings.artifact.doUnequip( h, false, false ); h.belongings.artifact = null; com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.SpiritForm.applyActiveArtifactEffect( null, new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern() ); log( "LAMP 삼위일체 " + glow( h ).iconTextDisplay() + " " + glow( h ).desc().replace( '\n', ' ' ) ); restLeft = 32; return; }
		if (pw == ++k){ check( glow( h ) == null, "랜턴: 삼위일체의 빛은 30턴 뒤 꺼짐" ); wear( h, LANTERN, 4, 5 ); worn.execute( h, "LIGHT" ); return; }
		if (pw == ++k){ info( worn ); return; }
		if (pw == ++k){ snap( "info" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( glow( h ) ) ); return; }
		if (pw == ++k){ snap( "buff" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndUseItem( null, worn ) ); return; }
		if (pw == ++k){ snap( "use" ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (pw == ++k){ snap( "bag" ); Messages.setup( Languages.ENGLISH ); info( worn ); return; }
		if (pw == ++k){ snap( "en" ); Messages.setup( Languages.KOREAN ); Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (pw == ++k){ info( worn ); return; }
		if (pw == ++k){ snap( "land" ); log( "LAMP 문제 " + pBad ); finishAll(); return; }
	}
	boolean lit( Hero h ) throws Exception { Field f = CharSprite.class.getDeclaredField( "light" ); f.setAccessible( true ); return f.get( h.sprite ) != null; }
	void omensStep( Hero h ) throws Exception {
		lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (resting( h )) return;
		waitUntil = System.currentTimeMillis() + 900; pw++; int k = 0; slow = 0.6f;
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (pw == ++k){ h.lvl = 8; h.updateHT( true ); h.HP = h.HT = 5000; h.belongings.armor = null; arena( h ); Dungeon.level.transitions.clear(); clear( h, 0, 0 ); wear( h, RELICS[7], 3, 60 ); near = put( new Gnoll(), 1, 0, 5000, true ); h.rest( false ); h.next(); return; }
		//혼자 붙은 적의 공격 결과 서른 번
		if (pw >= k + 1 && pw <= k + 30){ int q = pw - k; if (q > 1) omenCheck( h, true ); omenRead( h ); if (q == 2 || q == 5 || q == 9) shot( "blow", 3 ); if (q < 30){ waitUntil = System.currentTimeMillis() + 260; h.rest( false ); h.next(); } return; } k += 30;
		if (pw == ++k){ check( omNo == 0 && omHit > 2 && omMiss > 2, "부적: 공격 예지 맞은 것 " + omOK + " 틀린 것 " + omNo + " (맞음 " + omHit + "·빗나감 " + omMiss + ")" + omBad ); omOK = omNo = omMove = 0; omBad = "";
			clear( h, -5, 0 ); h.HP = h.HT; put( new Rat(), 5, 3, 500, true ); put( new Crab(), 5, -4, 500, true ); put( new Gnoll(), 4, 0, 500, true ); put( new Snake(), 5, 1, 500, true ); put( new Monk(), 2, 4, 500, true ); put( new Skeleton(), 5, -1, 500, true ); h.rest( false ); h.next(); return; }
		//여럿이 다가옴
		if (pw >= k + 1 && pw <= k + 12){ int q = pw - k; if (q > 1) omenCheck( h, false ); omenRead( h ); log( "OMEN" + omenSay() ); if (q <= 6) shot( "crowd", 6 ); if (q < 12){ waitUntil = System.currentTimeMillis() + 420; h.rest( false ); h.next(); } return; } k += 12;
		if (pw == ++k){ check( omNo == 0 && omMove > 3, "부적: 걸음 예지 맞은 것 " + omOK + " 틀린 것 " + omNo + " 걸음 " + omMove + omBad ); omOK = omNo = omMove = 0; omBad = "";
			clear( h, 0, 0 ); put( new Bat(), 4, 3, 500, true ); put( new DM100(), -4, -3, 500, true ); put( new Scorpio(), 4, -3, 500, true ); Mob w = put( new Rat(), -5, 4, 500, false ); w.state = w.WANDERING; w.beckon( at( 5, 4 ) ); h.rest( false ); h.next(); return; }
		if (pw >= k + 1 && pw <= k + 10){ int q = pw - k; if (q > 1) omenCheck( h, false ); omenRead( h ); log( "OMEN" + omenSay() ); if (q <= 4) shot( "odd", 4 ); if (q < 10){ waitUntil = System.currentTimeMillis() + 420; h.rest( false ); h.next(); } return; } k += 10;
		if (pw == ++k){ log( "OMEN 특이한 적 맞은 것 " + omOK + " 틀린 것 " + omNo + omBad ); check( omOK > 2 * omNo, "부적: 특이한 적도 대체로 맞음" );
			//모래시계
			clear( h, 0, 0 ); h.HP = h.HT; wear( h, RELICS[8], 3, 8 ); near = put( new Rat(), 1, 0, 200, true ); put( new Gnoll(), 2, 1, 40, true ); put( new Crab(), 5, 0, 200, true ); worn.execute( h, "ACTIVATE" ); return; }
		if (pw == ++k){ shot( "place_ask", 1 ); coinFits( "모래시계 창" ); film( "place", 8 ); omHP = h.HP; opt( 2 ); GameScene.handleCell( at( 2, 0 ) ); return; }
		if (pw == ++k){ live = 0; near.damage( 30, h ); find( Gnoll.class ).damage( 60, h ); shot( "place_hit", 1 ); check( charge() == 6 && near.HP == 200 && find( Gnoll.class ).HP == 40 && near.paralysed > 0, "모래시계: 충전 " + charge() + " 피해가 멈춤" + all() ); h.rest( false ); h.next(); return; }
		if (pw == ++k){ shot( "place_on", 1 ); check( h.HP == omHP && near.pos == at( 1, 0 ) && find( Crab.class ).buff( StoppedPlace.Held.class ) != null, "모래시계: 들어온 게도 멈춤, 영웅 " + omHP + "→" + h.HP + all() ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( near ) ); coinFits( "멈춘 적 정보" ); return; }
		if (pw == ++k){ closeAll(); reload(); return; }
		if (pw == ++k){ arenaZoom(); worn = h.belongings.artifact; near = find( Rat.class ); shot( "place_reload", 1 ); check( near != null && near.HP == 200 && near.paralysed > 0 && h.buff( StoppedPlace.class ) != null, "모래시계: 저장 뒤 유지" + all() ); film( "flow", 9 ); restLeft = 3; return; }
		if (pw == ++k){ live = 0; near = find( Rat.class ); check( near.HP < 200 - 25 && near.paralysed == 0 && find( Gnoll.class ) == null && h.buff( StoppedPlace.class ) == null, "모래시계: 한꺼번에 들어감" + all() ); 
			//풍요의 뿔
			clear( h, 0, 0 ); wear( h, RELICS[2], 6, 8 ); near = put( new Snake(), 2, 1, 100, true ); near.HP = 60; worn.execute( h, "SWALLOW" ); GameScene.handleCell( at( 2, 1 ) ); return; }
		if (pw == ++k){ check( near.isAlive() && charge() == 8, "뿔: 팔팔한 적은 안 삼킴 충전 " + charge() ); near.HP = 25; film( "swallow", 9 ); worn.execute( h, "SWALLOW" ); GameScene.handleCell( near.pos ); return; }
		if (pw == ++k){ live = 0; check( !near.isAlive() && !Dungeon.level.mobs.contains( near ) && charge() == 6 && h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.food.ChargrilledMeat.class ) != null, "뿔: 삼킴 충전 " + charge() + all() ); near = put( new Ghoul(), 2, 0, 100, true ); put( new Ghoul(), 4, 0, 100, true ); near.HP = 20; worn.execute( h, "SWALLOW" ); GameScene.handleCell( near.pos ); return; }
		if (pw == ++k){ check( !Dungeon.level.mobs.contains( near ) && h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.food.BananaMilk.class ) != null, "뿔: 구울은 다시 일어나지 않음" + all() ); near = put( new Goo(), 0, 2, 100, false ); near.HP = 5; worn.execute( h, "SWALLOW" ); GameScene.handleCell( near.pos ); return; }
		if (pw == ++k){ check( near.isAlive() && charge() == 4, "뿔: 보스는 못 삼킴 충전 " + charge() ); String r = ""; for (Class c : new Class[]{ Rat.class, Gnoll.class, Slime.class, Swarm.class, Skeleton.class, Thief.class, DM100.class, Guard.class, Necromancer.class, Bat.class, Brute.class, Shaman.RedShaman.class, Spinner.class, DM200.class, Ghoul.class, Elemental.FireElemental.class, Elemental.FrostElemental.class, Elemental.ShockElemental.class, Elemental.ChaosElemental.class, Warlock.class, Monk.class, Golem.class, Succubus.class, Eye.class, Scorpio.class, RipperDemon.class, Wraith.class, Mimic.class, Piranha.class }){ Mob m = (Mob) Reflection.newInstance( c ); r += " " + m.name() + "=" + com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HornMenu.dish( m ).name(); } log( "OMEN 차림표" + r );
			clear( h, 0, 0 ); pi = 0; return; }
		//설명 창
		if (pw == ++k){ int[] z = { 2, 7, 8 }; wear( h, RELICS[z[pi]], 3, -1 ); info( worn ); return; }
		if (pw == ++k){ snap( "info" + pi ); if (++pi < 3) pw -= 2; return; }
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 5000; return; }
		if (pw == ++k){ wear( h, RELICS[8], 3, 8 ); worn.execute( h, "ACTIVATE" ); return; }
		if (pw == ++k){ shot( "land_ask", 1 ); coinFits( "모래시계 창 가로" ); Messages.setup( Languages.ENGLISH ); closeAll(); worn.execute( h, "ACTIVATE" ); return; }
		if (pw == ++k){ shot( "land_ask_en", 1 ); coinFits( "모래시계 창 가로 영어" ); Messages.setup( Languages.KOREAN ); return; }
		if (pw == ++k){ log( "OMEN 끝 문제 " + pBad ); finishAll(); }
	}
	void powersStep( Hero h ) throws Exception {
		lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (resting( h )) return;
		waitUntil = System.currentTimeMillis() + 900; pw++; int k = 0; slow = 0.6f;
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (pw == ++k){ log( "POWER 영웅 " + h.heroClass + " 유물 " + h.belongings.artifact ); h.lvl = 20; h.updateHT( true ); h.HP = h.HT; arena( h ); clear( h, -3, 0 ); return; }
		//대도의 팔찌: 멀리 떨어진 아이템
		if (pw == ++k){ wear( h, RELICS[0], 2, 5 ); Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.food.Pasty(), at( 3, 2 ) ).sprite.drop(); Dungeon.observe(); return; }
		if (pw == ++k){ film( "hand", 8 ); worn.execute( h, "STEAL" ); GameScene.handleCell( at( 3, 2 ) ); return; }
		if (pw == ++k){ live = 0; check( h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.food.Pasty.class ) != null && Dungeon.level.heaps.get( at( 3, 2 ) ) == null && charge() == 4, "팔찌 그림자 손: 가방 " + h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.food.Pasty.class ) + " 충전 " + charge() );
			Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.Gold( 50 ), at( 2, -2 ) ).type = com.shatteredpixel.shatteredpixeldungeon.items.Heap.Type.CHEST; worn.execute( h, "STEAL" ); GameScene.handleCell( at( 2, -2 ) ); return; }
		if (pw == ++k){ check( charge() == 4 && Dungeon.level.heaps.get( at( 2, -2 ) ) != null, "팔찌: 상자는 못 가져옴" ); Dungeon.level.heaps.get( at( 2, -2 ) ).destroy(); clear( h, 0, 0 ); wear( h, RELICS[1], 5, 8 ); put( new Rat(), 4, 0, 60, true ); put( new Rat(), 4, 1, 60, true ); worn.execute( h, "STEALTH" ); return; }
		//그림자 망토: 자리를 뜨면 그림자, 멀리서 자리 바꾸기
		if (pw == ++k){ film( "shadow", 10 ); h.handle( at( -1, 1 ) ); h.next(); return; }
		if (pw == ++k){ h.handle( at( -2, 2 ) ); h.next(); return; }
		if (pw == ++k){ h.handle( at( -3, 3 ) ); h.next(); return; }
		if (pw == ++k){ live = 0; Mob s = find( RelicPhantoms.LeftShadow.class ); shot( "shadow_on", 1 ); check( s != null && h.invisible > 0, "망토: 그림자 " + (s == null ? "없음" : "@" + xy( s.pos )) + " 영웅 " + xy( h.pos ) + " 은신 " + h.invisible + all() ); if (s != null){ pw0 = xy( s.pos ) + " " + xy( h.pos ); h.handle( s.pos ); h.next(); } return; }
		if (pw == ++k){ Mob s = find( RelicPhantoms.LeftShadow.class ); shot( "shadow_swap", 1 ); check( s == null || (xy( h.pos ) + " " + xy( s.pos )).equals( pw0 ), "망토: 자리 바꿈 전 " + pw0 + " 뒤 영웅 " + xy( h.pos ) + " 그림자 " + (s == null ? "맞아서 흩어짐" : xy( s.pos )) + " 은신 " + h.invisible + all() ); restLeft = 18; return; }
		if (pw == ++k){ check( find( RelicPhantoms.LeftShadow.class ) == null, "망토: 그림자가 사라짐" + all() ); clear( h, -3, 0 ); return; }
		//피의 성배
		if (pw == ++k){ closeAll(); clear( h, -2, 0 ); wear( h, RELICS[3], 3, -1 ); Mob g = put( new Gnoll(), 0, 0, 100, false ); g.HP = 90; h.HP = h.HT; h.damage( h.HT - 10, new Rat() ); h.HP = 10; h.damage( 5, new Rat() ); h.HP = 40; h.damage( 30, new Rat() ); log( "POWER 성배 상태 " + worn.status() + " 기본 동작 " + worn.defaultAction() + " 체력 " + h.HP + "/" + h.HT ); worn.execute( h, "SCALES" ); GameScene.handleCell( g.pos ); film( "scales", 7 ); return; }
		if (pw == ++k){ live = 0; Mob g = find( Gnoll.class ); check( h.HP > h.HT * 0.4f && g.HP < 30 && worn.status().equals( "0%" ), "성배: 체력 " + h.HP + "/" + h.HT + " 놀 " + g.HP + "/" + g.HT + " 상태 " + worn.status() ); return; }
		//말린 장미: 빙의
		if (pw == ++k){ h.belongings.artifact.doUnequip( h, false, false ); h.belongings.artifact = null; rose( h ); arena( h ); clearKeep( h ); worn = rose; h.HP = h.HT; return; }
		if (pw == ++k){ if (spirit == null || !Actor.chars().contains( spirit )){ cf().setInt( rose, 100 ); rose.execute( h, "SUMMON" ); spirit = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero) find( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero.class ); } return; }
		if (pw == ++k){ put( new Gnoll(), 3, 0, 120, true ); put( new Crab(), 3, 2, 60, true ); Dungeon.observe(); log( "POWER 장미 전" + all() ); rose.execute( h, "DIRECT" ); GameScene.handleCell( find( Gnoll.class ).pos ); return; }
		if (pw == ++k){ shot( "possess_ask", 1 ); film( "possess", 9 ); opt( 1 ); return; }
		if (pw == ++k){ Mob g = find( Gnoll.class ); check( g != null && g.alignment == Char.Alignment.ALLY && find( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero.class ) == null, "장미: 빙의" + all() + " 장미 " + rose.status() ); restLeft = 4; return; }
		if (pw == ++k){ live = 0; shot( "possess_on", 1 ); log( "POWER 빙의 네 턴 뒤" + all() ); reload(); return; }
		if (pw == ++k){ rose = (com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose) h.belongings.artifact; worn = rose; Mob g = find( Gnoll.class ); check( g != null && g.alignment == Char.Alignment.ALLY && RosePossession.heldGhost() != null, "장미: 저장 뒤 빙의 유지" + all() + " 장미 " + rose.status() ); arenaZoom(); if (g != null){ g.HP = 1; g.damage( 99, h ); } return; }
		if (pw == ++k){ Mob g = find( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.GhostHero.class ); shot( "possess_end", 1 ); check( g != null && rose.status().endsWith( "%" ), "장미: 몸이 쓰러지면 유령이 나옴" + all() + " 경험치 " + h.exp + " 장미 " + rose.status() ); if (g != null) rose.execute( h, "DIRECT" ); GameScene.cancel(); return; }
		//에테르 사슬
		if (pw == ++k){ clear( h, -4, 0 ); wear( h, RELICS[5], 3, 11 ); put( new Rat(), 2, 0, 200, false ); near = put( new Gnoll(), 3, 1, 200, false ); film( "shackle", 9 ); worn.execute( h, "CAST" ); GameScene.handleCell( at( 2, 0 ) ); return; }
		if (pw == ++k){ live = 0; Mob r = find( Rat.class ), g = near; int g0 = g.HP; r.damage( 40, h ); check( r.buff( SoulShackle.class ) != null && g.HP == g0 - 20, "사슬: 이어짐" + all() ); Mob b = put( new Bat(), 5, 4, 40, false ); shot( "shackled", 1 ); g.destroy(); if (g.sprite != null) g.sprite.killAndErase(); b.destroy(); if (b.sprite != null) b.sprite.killAndErase(); r.damage( 10, h ); check( r.buff( SoulShackle.class ) == null, "사슬: 짝이 없으면 풀림" + all() ); return; }
		//자연의 신발
		if (pw == ++k){ clear( h, -4, 0 ); wear( h, RELICS[6], 3, 100 ); tile( -4, 0, Terrain.GRASS ); tile( 4, -3, Terrain.HIGH_GRASS ); tile( 4, -2, Terrain.HIGH_GRASS ); Arrays.fill( Dungeon.level.visited, true ); ((com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SandalsOfNature) worn).curSeedEffect = com.shatteredpixel.shatteredpixeldungeon.plants.Icecap.Seed.class; film( "root", 7 ); worn.execute( h, "PATH" ); GameScene.handleCell( at( 4, -3 ) ); return; }
		if (pw == ++k){ live = 0; check( h.pos == at( 4, -3 ) && charge() <= 83, "신발: 뿌리길 영웅 " + xy( h.pos ) + " 충전 " + charge() ); worn.execute( h, "ROOT" ); GameScene.handleCell( at( 2, -2 ) ); return; }
		if (pw == ++k){ int gr = 0; for (int n : PathFinder.NEIGHBOURS9) if (Dungeon.level.map[at( 2, -2 ) + n] == Terrain.HIGH_GRASS) gr++; shot( "sprout", 1 ); check( gr > 0, "신발: 자란 키 큰 풀 " + gr + " 충전 " + charge() ); return; }
		if (pw == ++k){ for (int x = -5; x < 6; x++) for (int y = -4; y < 5; y++) tile( x, y, Terrain.EMPTY ); return; }
		//불안정한 마법서
		if (pw == ++k){ clear( h, 0, 0 ); wear( h, RELICS[9], 5, 5 ); for (Item i : h.belongings.backpack.items.toArray( new Item[0] )) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll) i.detachAll( h.belongings.backpack ); Item sc = new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage(); sc.identify(); sc.collect(); sc.execute( h, "READ" ); waitUntil += 1200; return; }
		if (pw == ++k){ worn.execute( h, "READ" ); return; }
		if (pw == ++k){ shot( "margin", 1 ); check( top() != null, "마법서: 옮겨 적은 주문 고르는 창 " + worn.desc().replace( '\n', ' ' ) ); opt( 0 ); waitUntil += 1200; return; }
		if (pw == ++k){ check( charge() == 4 && !worn.desc().contains( "옮겨" ), "마법서: 충전 " + charge() ); closeAll(); return; }
		//연금술 도구
		if (pw == ++k){ clear( h, 0, 0 ); wear( h, RELICS[10], 10, 0 ); tile( 1, 0, Terrain.BOOKSHELF ); tile( 1, 1, Terrain.STATUE ); tile( -1, 0, Terrain.BARRICADE ); Dungeon.level.buildFlagMaps(); com.shatteredpixel.shatteredpixeldungeon.levels.traps.Trap t = new com.shatteredpixel.shatteredpixeldungeon.levels.traps.FrostTrap(); Dungeon.level.setTrap( t.reveal(), at( 0, 1 ) ); tile( 0, 1, Terrain.TRAP ); return; }
		if (pw >= k + 1 && pw <= k + 5){ int q = pw - k; if (q == 1){ shot( "dismantle0", 1 ); film( "dismantle", 8 ); } else log( "POWER 분해 에너지 " + charge() ); int[] c = { at( 1, 0 ), at( 1, 1 ), at( -1, 0 ), at( 0, 1 ), at( 0, 1 ) }; worn.execute( h, "DISMANTLE" ); GameScene.handleCell( c[q - 1] ); return; } k += 5;
		if (pw == ++k){ live = 0; GameScene.cancel(); shot( "dismantle1", 1 ); check( charge() == 7 && Dungeon.level.map[at( 1, 0 )] == Terrain.EMPTY && Dungeon.level.map[at( 1, 1 )] == Terrain.EMPTY && !Dungeon.level.traps.get( at( 0, 1 ) ).active, "도구 상자: 에너지 " + charge() ); return; }
		//해골 열쇠
		if (pw == ++k){ clear( h, -4, 0 ); wear( h, RELICS[11], 6, 6 ); tile( -3, 0, Terrain.DOOR ); tile( 4, 2, Terrain.DOOR ); Dungeon.level.buildFlagMaps(); Dungeon.level.visited[at( 4, 2 )] = true; worn.execute( h, "INSERT" ); GameScene.handleCell( at( -3, 0 ) ); return; }
		if (pw == ++k){ shot( "door_ask", 1 ); coinFits( "열쇠 창" ); film( "door", 8 ); opt( 1 ); GameScene.handleCell( at( 4, 2 ) ); waitUntil += 1200; return; }
		if (pw == ++k){ live = 0; check( h.pos == at( 4, 2 ) && charge() == 4, "열쇠: 영웅 " + xy( h.pos ) + " 충전 " + charge() ); warp( h, Dungeon.level, at( -4, 0 ) ); worn.execute( h, "INSERT" ); GameScene.handleCell( at( -3, 0 ) ); opt( 0 ); waitUntil += 900; return; }
		if (pw == ++k){ check( Dungeon.level.map[at( -3, 0 )] == Terrain.HERO_LKD_DR && charge() == 2, "열쇠: 잠그기도 됨 충전 " + charge() ); pi = 0; return; }
		//설명 창
		if (pw == ++k){ wear( h, RELICS[pi], 3, -1 ); info( worn ); return; }
		if (pw == ++k){ snap( "info" + (pi < 10 ? "0" : "") + pi ); if (++pi < RELICS.length) pw -= 2; return; }
		if (pw == ++k){ pages( h, HeroClass.COLLECTOR, "", 0 ); return; }
		if (pw == ++k){ snap( "about" ); reload(); return; }
		if (pw == ++k){ log( "POWER 끝 문제 " + pBad ); finishAll(); }
	}
	void arenaZoom(){ com.watabou.noosa.Camera.main.zoom( 6 ); com.watabou.noosa.Camera.main.snapTo( Dungeon.hero.sprite.center() ); }
	void clearKeep( Hero h ){ Mob g = spirit; for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m != g){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } h.pos = at( -2, 0 ); h.sprite.place( h.pos ); Dungeon.observe(); GameScene.updateFog(); }

	com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor cloth;
	void arm( Hero h, com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility a, int pts ){
		if (cloth == null || h.belongings.armor != cloth){ PlateArmor pa = new PlateArmor(); pa.identify(); h.belongings.armor = pa; cloth = com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor.upgrade( h, pa ); cloth.identify(); h.belongings.armor = cloth; cloth.activate( h ); }
		cloth.charge = 100; h.armorAbility = a; if (h.talents.size() > 3) h.talents.get( 3 ).clear(); Talent.initArmorTalents( h ); for (Talent t : h.talents.get( 3 ).keySet()) if (t != Talent.HEROIC_ENERGY) h.talents.get( 3 ).put( t, pts );
	}
	void art( Hero h, int cell ){ cloth.execute( h, "ABILITY" ); if (cell >= 0) GameScene.handleCell( cell ); }
	com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule tc(){ return com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get(); }
	//테이머 진화형 (12-27): 갈래 표 전부 진화시켜 능력치·저장·창 크기 확인 → 고르는 창 → 그림 → 능력 하나하나 → 실제 전투
	ArrayList<Class> evFrom = new ArrayList<>(), evTo = new ArrayList<>(); int evI = 0; Mob evM; String evBad = "";
	static float avgDmg( Mob m ){ float t = 0; for (int i = 0; i < 400; i++) t += m.damageRoll(); return t / 400 * TamerPartner.bond( m ).dmgMul(); }
	static float avgDR( Mob m ){ float t = 0; for (int i = 0; i < 300; i++) t += m.drRoll() + TamerPartner.bonusDR( m ); return t / 300; }
	static String evStat( Mob m ){ return "체력 " + m.HT + " 공 " + Math.round( avgDmg( m ) * 10 ) / 10f + " 명중 " + Math.round( TamerPartner.accuracy( m, m.attackSkill( null ) ) ) + " 회피 " + Math.round( TamerPartner.evasion( m, m.defenseSkill ) ) + " 방어 " + Math.round( avgDR( m ) * 10 ) / 10f; }
	//깨어진 이차원 26~29층의 그림 (빈 칸·엉뚱한 융단 조각이 없는지), 나락의 마법 막대, 엑스칼리버의 장비 약화 (12-28)
	int riS = 0, riD = 26, riI = 0, riT = 0; HashMap<String, Pixmap> riTex = new HashMap<>(); TreeMap<String, Integer> riBad = new TreeMap<>(), riSeen = new TreeMap<>(); long riCarpet = -1, riWell = -1; int riWellD = 0, riCell = 0;
	boolean riBlank( String tex, int idx ){
		Pixmap p = riTex.get( tex ); if (p == null) riTex.put( tex, p = new Pixmap( Gdx.files.internal( tex ) ) ); int cols = p.getWidth() / 16, x = idx % cols * 16, y = idx / cols * 16; if (y + 16 > p.getHeight()) return true;
		for (int i = 0; i < 16; i++) for (int j = 0; j < 16; j++) if ((p.getPixel( x + i, y + j ) & 0xFF) > 8) return false; return true;
	}
	void riTiles( com.watabou.noosa.Tilemap t, String tex, String who, Level q, int w, int ox0, int oy0 ) throws Exception {
		Field f = com.watabou.noosa.Tilemap.class.getDeclaredField( "data" ); f.setAccessible( true ); int[] d = (int[]) f.get( t ); if (d == null) return;
		for (int i = 0; i < d.length; i++) if (d[i] >= 0 && riBlank( tex, d[i] )){ int c = (ox0 + i % w) + (oy0 + i / w) * q.width(); if (who.equals( "바닥" ) && q.map[c] == Terrain.WATER) continue; String k = riD + "층 " + who + " 그림 " + d[i] + " 지형 " + q.map[c]; riBad.put( k, (riBad.containsKey( k ) ? riBad.get( k ) : 0) + 1 ); }
	}
	void riScan( long seed ) throws Exception {
		Field gs = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.class.getDeclaredField( "scene" ), ti = com.shatteredpixel.shatteredpixeldungeon.tiles.TerrainFeaturesTilemap.class.getDeclaredField( "instance" ); gs.setAccessible( true ); ti.setAccessible( true ); Object g0 = gs.get( null ), i0 = ti.get( null ); gs.set( null, null ); ti.set( null, null );
		Level k0 = Dungeon.level; int d0 = Dungeon.depth; long s0 = Dungeon.seed; ArrayList<Integer> g1 = new ArrayList<>( Dungeon.generatedLevels ); try { riScan2( seed ); } finally { Dungeon.generatedLevels.clear(); Dungeon.generatedLevels.addAll( g1 ); Dungeon.level = k0; Dungeon.depth = d0; Dungeon.seed = s0; PathFinder.setMapSize( k0.width(), k0.height() ); com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTileSheet.setupVariance( k0.map.length, Dungeon.seedCurDepth() ); gs.set( null, g0 ); ti.set( null, i0 ); }
	}
	void riScan2( long seed ) throws Exception {
		Dungeon.seed = seed; Dungeon.depth = riD; Dungeon.level = null; Dungeon.hero.pos = 0; Level q = Dungeon.newLevel(); Dungeon.level = q; int w = q.width(); com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTileSheet.setupVariance( q.map.length, Dungeon.seedCurDepth() );
		riTiles( new com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTerrainTilemap(), q.tilesTex(), "바닥", q, w, 0, 0 ); riTiles( new com.shatteredpixel.shatteredpixeldungeon.tiles.RaisedTerrainTilemap(), Assets.Environment.RAISED_TERRAIN, "풀", q, w, 0, 0 );
		riTiles( new com.shatteredpixel.shatteredpixeldungeon.tiles.TerrainFeaturesTilemap( q.plants, q.traps ), Assets.Environment.TERRAIN_FEATURES, "장식", q, w, 0, 0 ); riTiles( new com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonWallsTilemap(), q.tilesTex(), "벽", q, w, 0, 0 );
		ArrayList<Object> cs = new ArrayList<>(); cs.addAll( q.customTerrain ); cs.addAll( q.customTiles ); cs.addAll( q.customWalls );
		for (Object o : cs){
			com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap c = (com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap) o; String n = c.getClass().getSimpleName(); riSeen.put( riD + "층 " + n, (riSeen.containsKey( riD + "층 " + n ) ? riSeen.get( riD + "층 " + n ) : 0) + 1 ); com.watabou.noosa.Tilemap t = c.create(); riTiles( t, (String) fld( c, "texture" ), n, q, c.tileW, c.tileX, c.tileY );
			if (c instanceof com.shatteredpixel.shatteredpixeldungeon.tiles.custom.Carpet){ com.watabou.utils.SparseArray<Integer> ov = (com.watabou.utils.SparseArray<Integer>) fld( c, "tileOverrides" ); int[] d = (int[]) fld( t, "data" ); for (int i = 0; i < d.length; i++) if (ov.get( i ) == null && d[i] / 16 != 3){ String k = riD + "층 융단 조각 " + d[i]; riBad.put( k, (riBad.containsKey( k ) ? riBad.get( k ) : 0) + 1 ); } if (riCarpet < 0 && c.tileW >= 4 && c.tileH >= 4 && ov.get( 0 ) != null && ov.get( 0 ) == 85){ riCarpet = seed; } }
			if (n.equals( "HiddenWell" ) && riWell < 0){ riWell = seed; riWellD = riD; }
		}
	}
	void riGo( int d, long seed ){ Dungeon.seed = seed; Level.beforeTransition(); InterlevelScene.mode = InterlevelScene.Mode.RETURN; InterlevelScene.returnDepth = d; InterlevelScene.returnBranch = 0; InterlevelScene.returnPos = -1; Game.switchScene( InterlevelScene.class ); waitUntil += 6000; }
	String riHits( Hero h, Class wand, int lvl, float hp, int n ) throws Exception {
		int sum = 0, most = 0; for (int r = 0; r < 12; r++){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } int[][] at = { { 2, 0 }, { 3, 0 }, { 1, 1 }, { 3, 1 }, { 2, -1 } }; Class[] ks = { Golem.class, Monk.class, Warlock.class, Golem.class, Monk.class }; ArrayList<Mob> ms = new ArrayList<>();
			for (int i = 0; i < n; i++){ Mob m = (Mob) Reflection.newInstance( ks[i] ); m.pos = at( at[i][0], at[i][1] ); m.state = m.PASSIVE; GameScene.add( m ); m.HP = Math.round( m.HT * hp ); ms.add( m ); }
			Wand q = (Wand) mk( wand, lvl ); q.collect(); Field cu = Item.class.getDeclaredField( "curUser" ); cu.setAccessible( true ); cu.set( null, h ); int z = 0; while (z < 40){ boolean left = false; for (Mob m : ms) if (m.alignment == Char.Alignment.ENEMY && m.isAlive() && m.buff( Doom.class ) == null) left = true; if (!left) break; z++; q.onZap( new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, at( 2, 0 ), com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica.STOP_TARGET ) ); }
			q.detachAll( h.belongings.backpack ); sum += z; most = Math.max( most, z ); if (z >= 40 && r == 0) log( "RIFT 안 끝남 " + all() ); }
		return Math.round( sum / 1.2f ) / 10f + "번(최대 " + most + ")";
	}
	com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail riG; Mob riM; int riV = 0;
	void riSet( Mob m, boolean seen ) throws Exception { Field f = Mob.class.getDeclaredField( "enemySeen" ); f.setAccessible( true ); f.setBoolean( m, seen ); if (m.fieldOfView == null || m.fieldOfView.length != Dungeon.level.length()) m.fieldOfView = new boolean[Dungeon.level.length()]; Dungeon.level.updateFieldOfView( m, m.fieldOfView ); }
	int riHit( Hero h ){ int n = 0; for (int i = 0; i < 200; i++) if (Char.hit( h, riM, false )) n++; return n; }
	void riftStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 900; lastReal = System.currentTimeMillis(); slow = 0.6f; riS++; int k = 0; if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (riS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; h.lvl = 26; h.updateHT( true ); h.HP = h.HT; return; }
		if (riS == ++k){ Level keep = Dungeon.level; int kd = Dungeon.depth, kp = h.pos; long ks = Dungeon.seed, t0 = System.currentTimeMillis(); while (riD <= 29 && System.currentTimeMillis() - t0 < 3000){ try { riScan( 4100 + riI * 53 ); } catch (Throwable e){ String m = riD + "층 오류 " + e + " " + e.getStackTrace()[0]; riBad.put( m, 1 ); } if (++riI >= 30){ riI = 0; riD++; } } Dungeon.level = keep; Dungeon.depth = kd; h.pos = kp; Dungeon.seed = ks; waitUntil = 0; if (riD <= 29) riS--; return; }
		if (riS == ++k){ log( "RIFT 덧그림 " + riSeen ); check( riBad.isEmpty(), "26~29층 30판씩: 빈 그림·엉뚱한 조각 " + riBad ); log( "RIFT 융단 판 " + riCarpet + " 우물 판 " + riWell + "@" + riWellD ); if (riCarpet >= 0) riGo( 29, riCarpet ); return; }
		if (riS == ++k){ Level l = Dungeon.level; log( "RIFT 도착 " + Dungeon.depth + " " + l.getClass().getSimpleName() ); for (Mob m : l.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } Arrays.fill( l.mapped, true ); Arrays.fill( l.visited, true ); int n = 0; for (Object o : l.customTiles) if (o instanceof com.shatteredpixel.shatteredpixeldungeon.tiles.custom.Carpet){ com.shatteredpixel.shatteredpixeldungeon.tiles.custom.Carpet c = (com.shatteredpixel.shatteredpixeldungeon.tiles.custom.Carpet) o; if (c.tileW >= 4 && c.tileH >= 4){ for (int y = 1; y < c.tileH - 1 && n == 0; y++) for (int x = 1; x < c.tileW - 1 && n == 0; x++){ int e = c.tileX + x + (c.tileY + y) * l.width(); if (l.passable[e] && l.map[e] != Terrain.EXIT && l.map[e] != Terrain.ENTRANCE){ put( h, c.tileX + x, c.tileY + y ); n++; } } } } check( n > 0, "29층 석상방 융단 위" ); return; }
		if (riS == ++k){ shot( "carpet", 1 ); if (riWell >= 0) riGo( riWellD, riWell ); return; }
		if (riS == ++k){ if (riWell >= 0){ Level l = Dungeon.level; for (Object o : l.customTiles) if (o.getClass().getSimpleName().equals( "HiddenWell" )){ com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap c = (com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap) o; Arrays.fill( l.mapped, true ); Arrays.fill( l.visited, true ); for (int n : PathFinder.NEIGHBOURS8) { int e = c.tileX + c.tileY * l.width() + n; if (l.insideMap( e ) && l.passable[e] && l.map[e] != Terrain.CHASM){ put( h, e % l.width(), e / l.width() ); break; } } com.watabou.noosa.Camera.main.snapTo( c.tileX * 16 + 8, c.tileY * 16 + 8 ); } } return; }
		if (riS == ++k){ shot( "well", 1 ); return; }
		//나락의 마법 막대: 몇 번이면 다섯을 모두 타락시키는지
		if (riS == ++k){ arena( h ); h.lvl = 26; h.updateHT( true ); h.HP = h.HT; for (int lv : new int[]{ 0, 5, 10 }) log( "RIFT 막대 +" + lv + " 나락 다섯: 가득 " + riHits( h, WandOfAbyss.class, lv, 1f, 5 ) + " 절반 " + riHits( h, WandOfAbyss.class, lv, 0.5f, 5 ) + " | 나락 하나: 가득 " + riHits( h, WandOfAbyss.class, lv, 1f, 1 ) + " 절반 " + riHits( h, WandOfAbyss.class, lv, 0.5f, 1 ) + " | 타락 하나: 가득 " + riHits( h, WandOfCorruption.class, lv, 1f, 1 ) + " 절반 " + riHits( h, WandOfCorruption.class, lv, 0.5f, 1 ) ); return; }
		if (riS == ++k){ arena( h ); com.watabou.noosa.Camera.main.zoom( 5 ); near = null; int[][] at = { { 2, 0 }, { 3, 0 }, { 3, 1 } }; Class[] ks = { Golem.class, Monk.class, Warlock.class }; for (int i = 0; i < 3; i++){ Mob m = (Mob) Reflection.newInstance( ks[i] ); m.pos = at( at[i][0], at[i][1] ); m.state = m.PASSIVE; GameScene.add( m ); if (near == null) near = m; } rw = (Wand) mk( WandOfAbyss.class, 3 ); rw.collect(); film( "abyss", 8 ); rw.execute( h, "ZAP" ); GameScene.handleCell( near.pos ); waitUntil += 1800; return; }
		if (riS == ++k){ live = 0; AbyssTouch t = near.buff( AbyssTouch.class ); check( t != null && near.buff( Roots.class ) != null && Math.abs( AbyssTouch.power( near ) - 1.5f ) < 0.01f, "한 번 버팀: 나락의 손길 배율 " + AbyssTouch.power( near ) + " 상태" + buffsOf( near ) ); Bundle b = new Bundle(); b.put( "m", near ); Mob c = (Mob) b.get( "m" ); check( AbyssTouch.power( c ) == AbyssTouch.power( near ), "저장: 배율 " + AbyssTouch.power( c ) ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( near ) ); return; }
		if (riS == ++k){ snap( "mob" ); if (near.buff( AbyssTouch.class ) != null) show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( near.buff( AbyssTouch.class ) ) ); return; }
		if (riS == ++k){ snap( "touch" ); near.HP = 1; for (int i = 0; i < 6 && near.alignment == Char.Alignment.ENEMY; i++) rw.onZap( new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, near.pos, com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica.STOP_TARGET ) ); Corruption c = near.buff( Corruption.class ); check( c != null && c.deep && near.buff( AbyssTouch.class ) == null && Corruption.strengthen( near ) == 1.25f, "타락: 피해 배율 " + Corruption.strengthen( near ) + " 체력 " + near.HP + "/" + near.HT + buffsOf( near ) );
			if (c != null){ int hp = near.HP; for (int i = 0; i < 60; i++) c.act(); int lost = hp - near.HP; near.HP = near.HT / 2; int a = near.HP; rw.onZap( new com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica( h.pos, near.pos, com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica.STOP_TARGET ) ); check( near.HP - a == Math.round( near.HT * 0.25f ), "60턴에 잃은 체력 " + lost + "/" + near.HT + " (보통의 타락 " + near.HT * 60 / 100 + ") 폭발에 휘말려 회복 " + a + "→" + near.HP + " 상태" + buffsOf( near ) ); show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( c ) ); } return; }
		if (riS == ++k){ snap( "corrupt" ); info( rw ); return; }
		//엑스칼리버: 장비 약화를 받지 않음
		if (riS == ++k){ snap( "wand" ); com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Excalibur x = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Excalibur(); x.sealed = false; x.level( 10 ); x.identify(); Greatsword g = new Greatsword(); g.level( 10 ); g.identify(); g.collect(); h.belongings.weapon = x; String a = x.buffedLvl() + " " + x.min() + "~" + x.max(), b = g.buffedLvl() + " " + g.min() + "~" + g.max(); Buff.affect( h, Degrade.class, 30f ); String a2 = x.buffedLvl() + " " + x.min() + "~" + x.max(), b2 = g.buffedLvl() + " " + g.min() + "~" + g.max(); check( a.equals( a2 ) && !b.equals( b2 ), "장비 약화: 엑스칼리버 " + a + " → " + a2 + " | 특대검 " + b + " → " + b2 ); info( x ); return; }
		//뱀파이어: 피의 재생·안개 걸음의 소모량과 회복량, 안개 걸음의 투명화로는 기습할 수 없음
		if (riS == ++k){ snap( "excalibur" ); for (Buff b : h.buffs( Degrade.class )) b.detach(); arena( h ); as( h, HeroClass.VAMPIRE, HeroSubClass.NONE, false ); riG = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail(); riG.identify(); h.belongings.artifact = riG; riG.activate( h ); String r = ""; for (int lv : new int[]{ 1, 5, 10, 15, 20, 25, 30, 33 }){ h.lvl = lv; h.updateHT( true ); r += " | " + lv + "레벨 체력 " + h.HT + " 재생 " + com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.MEND.cost( h ) + "→" + com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.mending( h ) + " 걸음 " + com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.MIST.cost( h ); } log( "RIFT 성배" + r ); for (int i = 0; i < 2; i++) h.upgradeTalent( Talent.MIST_BODY ); riG.fillLife(); h.HP = 40; show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndGrailSkills( riG, h, true ) ); return; }
		if (riS == ++k){ snap( "grail" ); int hp = h.HP, c = riG.vitality(); riG.use( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.MEND ); check( h.HP - hp == com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.mending( h ) && c - riG.vitality() == com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.MEND.cost( h ), "피의 재생: 체력 " + hp + "→" + h.HP + " 생명력 " + c + "→" + riG.vitality() ); waitUntil += 1200; return; }
		if (riS == ++k){ riM = put( new Golem(), 4, 0, 500, true ); riM.defenseSkill = 4000; riM.state = riM.HUNTING; Dungeon.observe(); riG.fillLife(); riSet( riM, true ); riV = riG.vitality(); log( "RIFT 안개 전 기습 " + riM.surprisedBy( h ) ); riG.use( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill.MIST ); GameScene.handleCell( at( 3, 1 ) ); waitUntil += 1500; return; }
		if (riS == ++k){ MistShroud ms = h.buff( MistShroud.class ); String a = "투명 " + h.invisible + " 기습 " + riM.surprisedBy( h ) + " 명중 " + riHit( h ); check( ms != null && h.pos == at( 3, 1 ) && !riM.surprisedBy( h ) && riHit( h ) < 20, "안개 걸음 뒤: " + a + " 생명력 " + riV + "→" + riG.vitality() + buffsOf( h ) ); riSet( riM, false ); check( !riM.surprisedBy( h ), "적이 놓친 뒤에도 기습 아님" ); riM.state = riM.SLEEPING; check( riM.surprisedBy( h ), "잠든 적은 기습됨" ); riM.state = riM.HUNTING;
			show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoBuff( ms ) ); Buff.affect( h, Invisibility.class, 5f ); check( riM.surprisedBy( h ) && riHit( h ) == 200, "투명화의 물약이 함께면 기습됨: 명중 " + riHit( h ) ); h.buff( Invisibility.class ).detach(); return; }
		if (riS == ++k){ snap( "mist" ); check( h.buff( MistShroud.class ) != null, "안개 남음" ); h.sprite.attack( riM.pos ); h.attack( riM ); Invisibility.dispel(); riSet( riM, false ); check( h.invisible == 0 && h.buff( MistShroud.class ) == null && !riM.surprisedBy( h ), "치고 나면 안개가 걷히고 바로 다음도 기습 아님: 투명 " + h.invisible ); h.rest( false ); h.next(); return; }
		if (riS == ++k){ h.rest( false ); h.next(); return; }
		if (riS == ++k){ check( h.buff( MistShroud.Fading.class ) == null, "여운 사라짐" ); riSet( riM, false ); check( riM.surprisedBy( h ), "그 뒤에 적이 놓치면 다시 기습됨" ); Buff.affect( h, Invisibility.class, 5f ); check( riM.surprisedBy( h ) && riHit( h ) == 200, "보통의 투명화는 그대로 기습" ); info( riG ); return; }
		if (riS == ++k){ snap( "grailinfo" ); log( "RIFT 문제 " + pBad ); finishAll(); }
	}
	//현대 세계 상점가 (12-27): 길이 모두 이어지는지, 새 가게 다섯의 집기·메뉴판, 음식 29종 사 먹기, 저장과 예전 판 도시 바꾸기
	int maS = 0, maI = 0, maJ = 0; HashSet<String> maSeen = new HashSet<>(); HashMap<Class, Float> maHp = new HashMap<>();
	static final com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop[] MALL = { com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.FRUIT, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.CANDY, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.CHICKEN, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.BURGER, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.MEALKIT };
	static final int[][] MALL_IN = { { 5, 36 }, { 16, 36 }, { 6, 53 }, { 19, 53 }, { 30, 51 } };
	String maDesc = "";
	//기물 이름 (가게 집기 먼저, 없으면 도시 기물)
	String maName( int c ) throws Exception {
		Method m = com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class.getDeclaredMethod( "props" ); m.setAccessible( true ); com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.ModernProps p = (com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.ModernProps) m.invoke( Dungeon.level ); int w = Dungeon.level.width();
		String r = p.name( c % w, c / w ); maDesc = p.desc( c % w, c / w ); if (r != null) return r;
		String k = ((com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel) Dungeon.level).cityKey( c ); if (k == null) return null; maDesc = com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class, "prop_" + k + "_desc" ); if (!k.startsWith( "stall_" ) && !k.equals( "fountain" ) && !k.equals( "vending" )) maDesc += com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class, "use_" + k + "_0" ) + com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class, "use_" + k + "_1" ); return com.shatteredpixel.shatteredpixeldungeon.messages.Messages.get( com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class, "prop_" + k + "_name" );
	}
	com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop t ){ for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk && ((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk) m).shop == t) return (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk) m; return null; }
	Object fld( Object o, String n ) throws Exception { for (Class c = o.getClass(); c != null; c = c.getSuperclass()) try { Field f = c.getDeclaredField( n ); f.setAccessible( true ); return f.get( o ); } catch (NoSuchFieldException e){} throw new NoSuchFieldException( n ); }
	void marketStep( Hero h ) throws Exception {
		slow = 0.6f; waitUntil = System.currentTimeMillis() + 700; lastReal = System.currentTimeMillis(); maS++; int k = 0; Level l = Dungeon.level; int w = l.width(); if (h.buff( Hunger.class ) != null && maS < 200) h.buff( Hunger.class ).satisfy( 100 );
		if (maS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; h.lvl = 12; h.updateHT( true ); h.HP = h.HT; return; }
		if (maS == ++k){ Level.beforeTransition(); InterlevelScene.mode = InterlevelScene.Mode.RETURN; InterlevelScene.returnDepth = Dungeon.depth; InterlevelScene.returnBranch = com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.BRANCH; InterlevelScene.returnPos = -1; Game.switchScene( InterlevelScene.class ); waitUntil += 6000; return; }
		if (maS == ++k){
			if (!(l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel)){ check( false, "현대 도시에 못 감 " + l.getClass().getSimpleName() ); finishAll(); return; }
			com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel q = (com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel) l; Arrays.fill( l.mapped, true ); Arrays.fill( l.visited, true ); GameScene.updateFog(); shot( "arrive", 1 );
			PathFinder.buildDistanceMap( h.pos, l.passable ); int[] d = PathFinder.distance.clone(); int far = 0, open = 0, hid = 0, props = 0; String bad = "", bad2 = "", bad3 = ""; int front = 0; TreeSet<String> names = new TreeSet<>(), miss = new TreeSet<>();
			for (int c = 0; c < l.length(); c++){
				if (l.passable[c]){ open++; if (d[c] == Integer.MAX_VALUE){ hid++; if (bad.length() < 200) bad += " " + c % w + "," + c / w; } else far = Math.max( far, d[c] ); }
				if (q.isInteractive( c )){ props++; boolean ok = false; for (int n : PathFinder.NEIGHBOURS8) if (l.insideMap( c + n ) && l.passable[c + n] && d[c + n] != Integer.MAX_VALUE) ok = true; if (!ok) bad2 += " " + c % w + "," + c / w; }
				String nm = maName( c ), de = maDesc; if (nm != null){ names.add( nm ); if (nm.contains( "!!!" ) || de == null || de.contains( "!!!" )) miss.add( nm + "@" + c % w + "," + c / w ); }
				if (q.isInteractive( c ) && h.pos != c){ int f = q.frontOf( c, h.pos ); boolean ok = false; for (int n : PathFinder.NEIGHBOURS8) if (l.insideMap( f + n ) && l.passable[f + n] && d[f + n] != Integer.MAX_VALUE) ok = true; if (!ok) bad3 += " " + c % w + "," + c / w; else if (f != c) front++; }
			}
			check( w == 56 && l.height() == 62, "도시 크기 " + w + "x" + l.height() + " 지나갈 수 있는 칸 " + open + " 가장 먼 길 " + far );
			check( hid == 0 || hid <= 4, "못 가는 칸 " + hid + bad ); check( bad3.length() == 0, "누를 수 있는 기물 " + props + " 앞 칸에서 쓰는 것 " + front + bad2 + " 못 쓰는 것" + bad3 );
			check( miss.isEmpty(), "기물 이름 " + names.size() + "가지 글 없는 것 " + miss ); log( "MARKET 이름 " + names );
			String r = ""; for (Mob m : l.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk){ com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk) m; boolean ok = false; for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++){ int e = c.pos + x + y * w; if (l.insideMap( e ) && l.passable[e] && d[e] != Integer.MAX_VALUE) ok = true; } r += " " + c.shop + "@" + c.pos % w + "," + c.pos / w + " " + c.stock.size() + "종" + (ok ? "" : " 못 감 문제"); }
			check( !r.contains( "문제" ), "점원" + r ); for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop t : MALL) check( keeper( t ) != null, "가게 " + t );
			com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.give( 5000 ); maI = 0; return;
		}
		//가게마다: 안쪽 모습 → 점원과 이야기 → 메뉴판 → 집기 하나하나
		if (maS == ++k){ if (maI >= MALL.length){ maI = maJ = 0; maS++; return; } put( h, MALL_IN[maI][0], MALL_IN[maI][1] ); check( l.passable[h.pos], MALL[maI] + " 안쪽 서는 칸" ); maPhase = 0; return; }
		if (maS == ++k){
			if (maI >= MALL.length){ maI = 0; return; }
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( MALL[maI] ); String tag = MALL[maI].name().toLowerCase(); maPhase++;
			if (maPhase == 1){ shot( "in_" + tag, 1 ); c.interact( h ); }
			else if (maPhase == 2){ snap( "talk_" + tag ); c.openShop( null ); }
			else if (maPhase == 3){ snap( "shop_" + tag ); maCells = new ArrayList<>(); maSeen.clear(); for (int y = -4; y <= 4; y++) for (int x = -6; x <= 6; x++){ int e = h.pos + x + y * w; if (l.insideMap( e ) && ((com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel) l).isInteractive( e )){ Method sm = com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class.getDeclaredMethod( "shopAt", int.class ); sm.setAccessible( true ); String nm = sm.invoke( l, e ) == c.shop ? maName( e ) : null; if (nm != null && maSeen.add( nm )) maCells.add( e ); } } maNames = new ArrayList<>( maSeen ); }
			else if (maPhase % 2 == 0){ int i = maPhase / 2 - 2; if (i >= maCells.size()){ maI++; maPhase = 0; maS -= 2; return; } ((com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel) l).interact( maCells.get( i ) ); waitUntil += 200; }
			else { int i = maPhase / 2 - 2; Window t = top(); check( t != null, "집기 " + maCells.get( i ) % w + "," + maCells.get( i ) / w + " → " + (t == null ? "창 없음" : t.getClass().getSimpleName()) ); if (t != null) coinFits( tag + i ); closeAll(); }
			maS--; return;
		}
		//계산대 뒤 튀김기: 문 옆에서 눌러도 계산대 앞까지 걸어가 메뉴판이 열리는지
		if (maS == ++k){ put( h, 5, 53 ); maI = 0; h.handle( 1 + 48 * w ); h.next(); return; }
		if (maS == ++k){ if (top() == null && maI++ < 6){ maS--; return; } check( top() != null, "튀김기를 누르면 계산대까지 걸어가 메뉴판 " + h.pos % w + "," + h.pos / w ); closeAll(); maI = maJ = 0; return; }
		//29가지를 하나씩 사 먹음
		if (maS == ++k){
			if (maI >= MALL.length){ maI = 0; check( maHp.size() == 29, "사 먹은 새 음식 " + maHp.size() + "가지" ); return; }
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( MALL[maI] ); if (maJ >= c.stock.size()){ maI++; maJ = 0; maS--; waitUntil = 0; return; }
			Item p = c.stock.get( maJ ); int coins = com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count(), left = c.counts.get( maJ ); boolean ok = c.buy( maJ, 1 ); Item got = h.belongings.getItem( p.getClass() );
			for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type != Buff.buffType.NEUTRAL && !(b instanceof Hunger)) b.detach();
			if (got == null || !(got instanceof com.shatteredpixel.shatteredpixeldungeon.items.food.Food)){ log( "MARKET 음식 아님 " + p.name() + " " + ok ); if (got != null) got.detachAll( h.belongings.backpack ); maJ++; maS--; waitUntil = 0; return; }
			h.HP = h.HT / 3; Hunger hu = Buff.affect( h, Hunger.class ); hu.affectHunger( -300 ); int hp = h.HP, hun = hu.hunger(); float t0 = Actor.now(); Buff.affect( h, Burning.class ).reignite( h ); Buff.affect( h, Weakness.class, 20f ); Buff.affect( h, Vertigo.class, 20f ); Buff.affect( h, Cripple.class, 20f ); Buff.affect( h, Chill.class, 5f );
			boolean mine = p.getClass().getPackage().getName().endsWith( "items.modern" ) && maHp.size() < 40 && ItemSpriteSheet_isMarket( p.image() ); String nm = p.name(); Field cd = Actor.class.getDeclaredField( "time" ); cd.setAccessible( true ); float before = cd.getFloat( h );
			got.execute( h, com.shatteredpixel.shatteredpixeldungeon.items.food.Food.AC_EAT ); float spent = cd.getFloat( h ) - before; if (mine) maHp.put( p.getClass(), 1f );
			check( ok && !nm.contains( "!!!" ) && !p.desc().contains( "!!!" ) && hu.hunger() < hun, (mine ? "새 음식 " : "음식 ") + nm + " " + (coins - com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count()) + "코인(값 " + p.value() + ") 남은 " + left + "→" + c.counts.get( maJ ) + " 체력 " + hp + "→" + h.HP + "/" + h.HT + " 배고픔 " + hun + "→" + hu.hunger() + " 턴 " + spent + " 효과" + buffsOf( h ) + " 방어막 " + h.shielding() );
			Item rest = h.belongings.getItem( p.getClass() ); if (rest != null && !mine) rest.detachAll( h.belongings.backpack ); maJ++; maS--; waitUntil = System.currentTimeMillis() + 1300; return;
		}
		if (maS == ++k){ for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE) b.detach(); h.HP = h.HT; int n = 0; for (Class c : maHp.keySet()){ Item i = (Item) Reflection.newInstance( c ); if (n++ < 20) i.collect(); } show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (maS == ++k){ snap( "bag" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.modern.Dalgona() ); return; }
		if (maS == ++k){ snap( "info" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.modern.CreamPastaKit() ); maI = 0; return; }
		if (maS == ++k){ if (maI == 0) snap( "info2" ); int[][] V = { { 9, 43 }, { 9, 35 }, { 8, 57 }, { 24, 57 }, { 40, 58 }, { 46, 50 } }; if (maI >= V.length){ maI = 0; return; } put( h, V[maI][0], V[maI][1] ); check( l.passable[h.pos], "거리 칸 " + V[maI][0] + "," + V[maI][1] ); maPhase = 1; return; }
		if (maS == ++k){ if (maPhase == 1){ shot( "street" + maI, 1 ); maI++; maPhase = 0; maS -= 2; } return; }
		if (maS == ++k){ Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 4500; maI = 0; return; }
		if (maS == ++k){ int[][] V = { { 10, 36 }, { 14, 52 }, { 31, 52 }, { 24, 57 } }; if (maI >= V.length) return; put( h, V[maI][0], V[maI][1] ); com.watabou.noosa.Camera.main.zoom( 4 ); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); maPhase = 1; return; }
		if (maS == ++k){ if (maPhase == 1){ shot( "wide" + maI, 1 ); maI++; maPhase = 0; maS -= 2; } return; }
		if (maS == ++k){ keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.CANDY ).openShop( null ); return; }
		if (maS == ++k){ snap( "shop_wide" ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4500; return; }
		//저장했다 이어 하기 → 같은 도시 그대로
		if (maS == ++k){ put( h, 9, 43 ); maLeft = keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.CHICKEN ).counts.toString(); l.drop( new com.shatteredpixel.shatteredpixeldungeon.items.modern.Apple().quantity( 7 ), h.pos ); reload(); return; }
		if (maS == ++k){ check( l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel && h.pos == 9 + 43 * w && keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.CHICKEN ).counts.toString().equals( maLeft ), "이어 하기: 같은 자리 " + h.pos % w + "," + h.pos / w + " 치킨집 재고 " + maLeft + " = " + keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.CHICKEN ).counts ); shot( "again", 1 ); Field f = com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.class.getDeclaredField( "cityVersion" ); f.setAccessible( true ); f.setInt( l, 2 ); reload(); return; }
		if (maS == ++k){ int n = 0; for (com.shatteredpixel.shatteredpixeldungeon.items.Heap z : l.heaps.valueList()) for (Item i : z.items) if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.modern.Apple) n += i.quantity(); check( l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel && !((com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel) l).outdated() && l.passable[h.pos] && n == 7, "예전 판 도시 → 새 도시: 선 자리 " + h.pos % w + "," + h.pos / w + " 두고 온 사과 " + n ); shot( "renew", 1 ); return; }
		log( "MARKET 문제 " + pBad ); finishAll();
	}
	//30층 요그제바 분체 (12-28): 새 배치·시야·투구 인간 → 변신 컷씬 → 큰 기사, 기술마다 예고와 터지는 그림, 피할 수 있는지, 분열, 저장
	int fgS = 0, fgN = 0, fgHP = 0; String fgMove = ""; HashMap<String, Integer> fgSeen = new HashMap<>(); boolean fgSplit = false, fgSaved = false;
	com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment frag(){ for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment) return (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment) m; return null; }
	//기술을 하나씩 시켜 겨눔부터 터짐까지 찍음: 사람 0 1 2 3 6 → 변신 → 큰 기사 2 3 4 5 6 7, 자리도 바꿔 가며
	int[][] FGP = { { 0, 0, -4, 0 }, { 0, 1, 3, 2 }, { 0, 2, 1, 1 }, { 0, 3, 3, 0 }, { 0, 6, -3, 1 }, { 0, 0, 2, -3 }, { 1, 2, 2, 1 }, { 1, 2, -2, -1 }, { 1, 3, -4, 1 }, { 1, 4, 3, 1 }, { 1, 5, 5, 1 }, { 1, 5, -1, 5 }, { 1, 6, -3, 2 }, { 1, 7, 4, 0 }, { 1, 3, 0, -6 } }; int fgP = 0;
	void fragShow( Hero h, com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel l, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment b ) throws Exception {
		slow = 0.4f; int w = l.width(); fgN++;
		if (fgP >= FGP.length){ echoStep( h, l, b ); return; }
		//정보 창 (12-28: 세로 화면에서 양옆이 잘리던 것): 사람일 때·큰 기사일 때 한 번씩
		if (fgInfo < (b.human() ? 1 : 2) * 2 && (b.human() || fgP > 6)){ if (b.human() ? fgInfo == 0 : fgInfo < 3){ closeAll(); show( com.shatteredpixel.shatteredpixeldungeon.windows.WndCorruptedInfo.of( b ) ); fgInfo = b.human() ? 1 : 3; waitUntil = System.currentTimeMillis() + 1200; } else { fragInfoFits( b.human() ? "사람" : "기사" ); shot( "info" + (b.human() ? 0 : 1), 1 ); fgInfo = b.human() ? 2 : 4; closeAll(); waitUntil = System.currentTimeMillis() + 800; } return; }
		int[] p = FGP[fgP / 1]; if (p[0] == 1 && b.human()){ b.HP = b.HT / 2 + 5; film( "shift", 130 ); b.damage( 20, h ); h.rest( false ); waitUntil = System.currentTimeMillis() + 2000; return; }
		if (fgSplit){ if (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( b ) || fgHP-- > 0){ if (fgHP == 2 && live == 0) film( "s" + (fgP < 10 ? "0" : "") + fgP, 24 ); h.rest( false ); waitUntil = System.currentTimeMillis() + 900; return; } fgSplit = false; live = 0; fgP++; waitUntil = System.currentTimeMillis() + 1200; return; }
		int bp = l.centerCell() + (fgP % 2 == 0 ? 0 : -w), hp = bp + p[2] + p[3] * w; if (!l.passable[hp]) hp = l.centerCell() + w * 3; b.pos = bp; b.sprite.place( bp ); warp( h, l, hp ); com.watabou.noosa.Camera.main.snapTo( b.sprite.center() );
		Field f = b.getClass().getDeclaredField( "move" ); f.setAccessible( true ); f.setInt( b, p[1] ); f = b.getClass().getDeclaredField( "rest" ); f.setAccessible( true ); f.setInt( b, 4 ); f = b.getClass().getDeclaredField( "combo" ); f.setAccessible( true ); f.setInt( b, 0 ); f = Mob.class.getDeclaredField( "enemy" ); f.setAccessible( true ); f.set( b, h );
		Method u = b.getClass().getDeclaredMethod( "use", int.class, Char.class ); u.setAccessible( true ); boolean ok = (Boolean) u.invoke( b, p[1], h ); check( ok, "기술 " + (p[0] == 0 ? "사람 " : "기사 ") + p[1] + " 자세 " + b.stance() + strikesOf( h ) ); if (p[1] == 7){ f = b.getClass().getDeclaredField( "collapseCells" ); f.setAccessible( true ); int c = ((int[]) f.get( b ))[0]; com.watabou.noosa.Camera.main.snapTo( new com.watabou.utils.PointF( c % w * 16 + 8, c / w * 16 + 8 ) ); h.sprite.place( h.pos ); } fgSplit = true; fgHP = 2; live = 0; shot( "aim" + (fgP < 10 ? "0" : "") + fgP, 1 ); waitUntil = System.currentTimeMillis() + 900;
	}
	int fgInfo = 0, ecS = 0; boolean ecDone = false;
	void fragInfoFits( String when ) throws Exception { com.shatteredpixel.shatteredpixeldungeon.ui.Window w = top(); Field f = com.shatteredpixel.shatteredpixeldungeon.ui.Window.class.getDeclaredField( "chrome" ); f.setAccessible( true ); com.watabou.noosa.NinePatch c = (com.watabou.noosa.NinePatch) f.get( w ); Field a = com.shatteredpixel.shatteredpixeldungeon.windows.WndCorruptedInfo.class.getDeclaredField( "WIDTH" ); a.setAccessible( true ); int in = a.getInt( w ); check( c.width() <= PixelScene.uiCamera.width && c.height() <= PixelScene.uiCamera.height, "정보 창 " + when + " 틀 " + c.width() + "x" + c.height() + " 안 " + in + " 화면 " + PixelScene.uiCamera.width + "x" + PixelScene.uiCamera.height ); coinFits( "분체 정보 " + when ); }
	//메아리 다섯: 기술마다 아무 자리에서 200번 겨누게 해 한 걸음에 피할 칸이 늘 있는지, 둘이 함께 겨눠도 되는지
	void echoStep( Hero h, com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel l, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment b ) throws Exception {
		waitUntil = System.currentTimeMillis() + 1500; ecS++; int w = l.width(); Class E = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho.class; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho.Kind[] K = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho.Kind.values(); Method aim = E.getDeclaredMethod( "aim", Char.class ); aim.setAccessible( true );
		if (!ecDone){ ecDone = true; for (Buff q : b.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class ).toArray( new Buff[0] )) q.detach(); b.pos = l.centerCell(); b.sprite.place( b.pos ); ArrayList<Integer> open = new ArrayList<>(); for (int c = 0; c < l.length(); c++) if (l.playable( c ) && l.passable[c] && !l.avoid[c]) open.add( c );
			for (int two = 0; two < 2; two++) for (int k = 0; k < K.length; k++){ if (K[k] == com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho.Kind.KING) continue; int used = 0, hitMe = 0, stuck = 0, cells = 0; for (int n = 0; n < 200; n++){
				h.pos = open.get( Random.Int( open.size() ) ); ArrayList<com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho> es = new ArrayList<>(); for (int q = 0; q <= two; q++){ int c = -1; for (int t = 0; t < 60 && c == -1; t++){ int z = open.get( Random.Int( open.size() ) ); if (Actor.findChar( z ) == null && l.distance( z, h.pos ) <= (K[k].ordinal() == 0 ? 2 : 5)) c = z; } if (c == -1) continue; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho e = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho(); e.setup( q == 0 ? K[k] : K[Random.Int( 3 )], c ); e.pos = c; l.mobs.add( e ); Actor.add( e ); e.sprite().link( e ); es.add( e ); }
				l.updateFieldOfView( h, l.heroFOV ); for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho e : es) if ((Boolean) aim.invoke( e, h )) used++;
				HashSet<Integer> d = new HashSet<>(); for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho e : es) for (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike st : e.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class )){ Field f = st.getClass().getDeclaredField( "cells" ); f.setAccessible( true ); for (int c : (int[]) f.get( st )) d.add( c ); } cells += d.size();
				if (d.contains( h.pos )){ hitMe++; boolean ok = false; for (int nb : PathFinder.NEIGHBOURS8){ int c = h.pos + nb; if (l.passable[c] && !l.avoid[c] && !d.contains( c ) && Actor.findChar( c ) == null) ok = true; } if (!ok) stuck++; }
				for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho e : es){ for (Buff q : e.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.class ).toArray( new Buff[0] )) q.detach(); l.mobs.remove( e ); Actor.remove( e ); } }
				check( stuck == 0 && used > 0, "메아리 " + K[k] + (two == 1 ? " + 다른 메아리" : "") + " 겨눔 " + used + " 영웅이 걸림 " + hitMe + " 못 피함 " + stuck + " 평균 칸 " + cells / 200 ); }
			com.shatteredpixel.shatteredpixeldungeon.effects.TargetedCell.clear(); warp( h, l, l.centerCell() + w * 4 ); return; }
		//눈으로 볼 것: 메아리마다 하나씩 불러 겨누고 터짐
		int k = (ecS - 2) / 4, st = (ecS - 2) % 4; if (k >= K.length){ log( "FRAG 보여 주기 끝 문제 " + pBad ); finishAll(); return; }
		if (st == 0){ closeAll(); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho e = new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho(); int c = h.pos + 2 - w; e.setup( K[k], c ); e.pos = c; GameScene.add( e ); e.speak(); check( !e.name().contains( "!!!" ) && !e.description().contains( "!!!" ), e.name() + ": " + e.description().replace( '\n', ' ' ) ); return; }
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho e = null; for (Mob m : l.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho) e = (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho) m; if (e == null) return;
		if (st == 1){ aim.invoke( e, h ); shot( "echo" + k, 1 ); return; } if (st == 2){ film( "echo" + k + "hit", 8 ); h.rest( false ); return; }
		live = 0; e.destroy(); if (e.sprite != null) e.sprite.killAndErase(); for (Mob m : l.mobs.toArray( new Mob[0] )) if (m instanceof Wraith){ m.destroy(); m.sprite.killAndErase(); }
	}
	int fgInt( Object o, String n ) throws Exception { Field f = o.getClass().getDeclaredField( n ); f.setAccessible( true ); return f.getInt( o ); }
	void fragStep( Hero h, Sc s ) throws Exception {
		Level l = Dungeon.level; lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel lv = l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel ? (com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel) l : null; com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment b = lv == null ? null : frag(); boolean tall = s.name.endsWith( "0" );
		if (fgS < 5){ waitUntil = System.currentTimeMillis() + 1200; slow = 1f; fgS++; int k = 0;
			if (fgS == ++k){ if (tall) Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; h.lvl = 28; h.updateHT( true ); h.HT = h.HP = GOD; Greatsword g = new Greatsword(); g.level( 6 ); g.identify(); h.belongings.weapon = g; h.STR = 20; if (s.name.contains( "S" )) Dungeon.challenges |= Challenges.STRONGER_BOSSES; return; }
			if (fgS == ++k){ riGo( 30, 771 + (tall ? 0 : 5) ); return; }
			if (fgS == ++k){ if (lv == null){ check( false, "30층에 못 감 " + l.getClass().getSimpleName() ); finishAll(); return; } int f = 0, v = 0, r = 0; for (int c = 0; c < l.length(); c++){ if (l.map[c] == Terrain.CHASM) v++; if (l.map[c] == Terrain.CUSTOM_DECO) r++; if (l.passable[c]) f++; } check( l.width() == 35 && l.height() == 37 && r > 60, "30층 " + l.width() + "x" + l.height() + " 바닥 " + f + " 허공 " + v + " 난간 " + r ); shot( "arrive", 1 ); PathFinder.buildDistanceMap( h.pos, l.passable ); check( PathFinder.distance[lv.centerCell()] < 99, "입구에서 가운데까지 " + PathFinder.distance[lv.centerCell()] ); return; }
			if (fgS == ++k){ warp( h, l, lv.centerCell() + l.width() * 5 ); h.next(); film( "appear", 14 ); waitUntil += 2500; return; }
			if (fgS == ++k){ live = 0; int seen = 0; for (int c = 0; c < l.length(); c++) if (l.heroFOV[c]) seen++; check( b != null && b.human() && l.locked, "투구 인간 나타남, 보이는 칸 " + seen + " 체력 " + (b == null ? 0 : b.HP) ); taken = maxHit = trapped = dodges = 0; lastHP = h.HP; fgN = 0; fgHP = 0; return; }
		}
		if (top() != null && fgInfo % 2 == 0 && !(top() instanceof com.shatteredpixel.shatteredpixeldungeon.levels.FragmentShift)) closeAll();
		if (lastHP > 0 && h.HP < lastHP){ int d = lastHP - h.HP; taken += d; maxHit = Math.max( maxHit, d ); log( "FRAG 맞음 " + d + " (" + fgMove + ")" ); } h.HP = lastHP = GOD; h.HT = GOD;
		if (fgS >= 20){ //끝난 뒤
			waitUntil = System.currentTimeMillis() + 2500; fgS++; if (fgS == 21){ int v = 0; for (int c = 0; c < l.length(); c++) if (l.map[c] == Terrain.CUSTOM_DECO) v++; check( b == null && !l.locked, "쓰러뜨림, 난간 되돌아옴 " + v ); shot( "won", 1 ); return; } log( "FRAG 문제 " + pBad ); finishAll(); return; }
		if (b == null){ fgS = 20; waitUntil = System.currentTimeMillis() + 3000; return; }
		if (s.name.endsWith( "1" )){ fragShow( h, lv, b ); return; }
		turns++; fgN++; slow = 0.5f; waitUntil = System.currentTimeMillis() + 60; int hp = b.HP;
		String mv = b.human() ? "h" : "g"; int m = fgInt( b, "move" ); boolean pend = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.pending( b ); fgMove = mv + m;
		if (pend){ String key = mv + m + (m == 4 ? (fgInt( b, "combo" ) > 0 ? "a" : "b") : ""); int n = fgSeen.containsKey( key ) ? fgSeen.get( key ) : 0; fgSeen.put( key, n + 1 ); if (n == 0) shot( "aim_" + key, 1 ); }
		if (m == 7 && b.stance() == com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment.Stance.RAISED){ Field cf = b.getClass().getDeclaredField( "collapseCells" ); cf.setAccessible( true ); int[] cc = (int[]) cf.get( b ); if (cc != null){ fgSeen.merge( "g7", 1, Integer::sum ); String r = ""; for (int c : cc) r += " " + c % l.width() + "," + c / l.width(); log( "FRAG 붕괴" + r ); if (fgSeen.get( "g7" ) == 1){ com.watabou.noosa.Camera.main.snapTo( new com.watabou.utils.PointF( cc[0] % l.width() * 16 + 8, cc[0] / l.width() * 16 + 8 ) ); film( "col", 16 ); } } }
		else if (live > 0 && System.currentTimeMillis() - live > 2500) live = 0;
		if (fgN % 25 == 0) log( "FRAG t" + fgN + " " + (b.human() ? "사람" : "기사") + " 체력 " + b.HP + " 받은 피해 " + taken + " 피함 " + dodges + " 갇힘 " + trapped + " 쓴 기술 " + fgSeen + (b.splitting() ? " 분열중" : "") );
		//저장했다 이어 하기 (사람 모습일 때 한 번)
		if (!fgSaved && fgN == 30){ fgSaved = true; fgHP = b.HP; reload(); return; }
		if (fgSaved && fgHP > 0){ check( b.human() && b.HP == fgHP && l.locked == false || b.HP == fgHP, "이어 하기: 체력 " + fgHP + "→" + b.HP + " 사람=" + b.human() + " 잠김=" + l.locked ); l.locked = true; shot( "again", 1 ); fgHP = 0; }
		if (b.human() && fgN > 110 || b.human() && fgSeen.size() >= 4 && fgN > 60){ log( "FRAG 변신 t" + fgN ); film( "shift", 130 ); b.damage( b.HP, h ); fgN = 200; h.rest( false ); waitUntil += 9000; return; }
		if (fgN == 201){ check( !b.human() && lv.isOpened() && !b.breaking(), "변신 끝: 큰 기사 " + !b.human() + " 벽 무너짐 " + lv.isOpened() + " 자리 " + (b.pos == lv.centerCell()) ); live = 0; int seen = 0; for (int c = 0; c < l.length(); c++) if (l.heroFOV[c]) seen++; log( "FRAG 보이는 칸 " + seen + "/" + l.length() + " 배율 " + com.watabou.noosa.Camera.main.zoom ); shot( "great", 1 ); }
		if (!b.human() && !fgSplit && fgN > 330){ fgSplit = true; log( "FRAG 분열 받은 피해 " + taken ); b.damage( b.HP, h ); h.rest( false ); film( "split", 10 ); return; }
		if (b.splitting()){ for (Mob q : l.mobs.toArray( new Mob[0] )) if (q instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.BossEcho && fgN % 6 == 0){ q.damage( 9999, h ); break; } h.rest( false ); return; }
		if (fgSplit && fgN > 430){ log( "FRAG 마무리 받은 피해 " + taken + " 가장 큰 " + maxHit + " 피함 " + dodges + " 갇힘 " + trapped ); film( "die", 20 ); b.damage( 99999, h ); h.rest( false ); waitUntil += 4000; return; }
		int to = flee( h ); if (to == -2){ trapped++; log( "FRAG 갇힘 " + fgMove + strikesOf( h ) ); shot( "trapped", 3 ); } else if (to == -3){ h.rest( false ); return; } else if (to != -1){ if (Actor.findChar( to ) == null) dodges++; go( h, to ); return; }
		HashSet<Integer> bad = danger(); if (bad.contains( h.pos ) && h.buff( Roots.class ) == null) for (int n : PathFinder.NEIGHBOURS8){ int c = h.pos + n; if (l.passable[c] && !l.avoid[c] && !bad.contains( c ) && Actor.findChar( c ) == null){ go( h, c ); return; } }
		if (!b.human() && b.HP < b.HT * 0.3f && !fgSplit) b.HP = (int) (b.HT * 0.45f); if (b.human() && b.HP < b.HT * 0.6f) b.HP = (int) (b.HT * 0.9f); if (fgSplit && b.HP < 100) b.HP = 200;
		if (l.distance( h.pos, b.pos ) <= 1 || fgN % 3 != 0) go( h, b.pos ); else h.rest( false );
	}

	//현대 도시 음식 60종 (12-28): 가게마다 몇 가지인지, 메뉴판, 하나씩 사 먹기, 도감 글
	void foodsStep( Hero h ) throws Exception {
		waitUntil = System.currentTimeMillis() + 700; lastReal = System.currentTimeMillis(); maS++; int k = 0; Level l = Dungeon.level; if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop[] S = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.values();
		if (maS == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; h.lvl = 12; h.updateHT( true ); h.HP = h.HT; return; }
		if (maS == ++k){ Level.beforeTransition(); InterlevelScene.mode = InterlevelScene.Mode.RETURN; InterlevelScene.returnDepth = Dungeon.depth; InterlevelScene.returnBranch = com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.BRANCH; InterlevelScene.returnPos = -1; Game.switchScene( InterlevelScene.class ); waitUntil += 6000; return; }
		if (maS == ++k){ int all = 0; for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop t : S){ com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( t ); if (c == null) continue; int n = 0, f = 0; String r = ""; for (Item i : c.stock){ if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.food.Food) f++; if (i.getClass().getName().contains( "ModernFoods" )){ n++; r += " " + i.name(); if (i.name().contains( "!!!" ) || i.desc().contains( "!!!" ) || Messages.get( i, "eat_msg" ).contains( "!!!" ) || Messages.get( i, "discover_hint" ).contains( "!!!" )) r += "(글 없음!)"; } } all += n; if (f > 0) check( n >= 5 && !r.contains( "!)" ), "가게 " + t + " 음식 " + f + "가지, 새 음식 " + n + ":" + r ); }
			check( all == 105 + 5 - 4, "새 음식 모두 " + all ); com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.give( 20000 ); maI = maJ = 0; return; }
		if (maS == ++k){ if (maI >= S.length){ maI = 0; closeAll(); return; } com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( S[maI] ); boolean food = false; if (c != null) for (Item i : c.stock) if (i.getClass().getName().contains( "ModernFoods" )) food = true; if (!food){ maI++; maS--; waitUntil = 0; return; }
			if (maPhase == 0){ closeAll(); c.openShop( null ); maPhase = 1; } else { snap( "shop_" + S[maI].name().toLowerCase() ); maPhase = 0; maI++; } maS--; return; }
		if (maS == ++k){
			if (maI >= S.length){ check( maHp.size() == 105, "사 먹은 새 음식 " + maHp.size() ); maI = 0; return; }
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( S[maI] ); if (c == null || maJ >= c.stock.size()){ maI++; maJ = 0; maS--; waitUntil = 0; return; }
			Item p = c.stock.get( maJ++ ); maS--; if (!p.getClass().getName().contains( "ModernFoods" )){ waitUntil = 0; return; }
			boolean ok = c.buy( maJ - 1, 1 ); Item got = h.belongings.getItem( p.getClass() ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type != Buff.buffType.NEUTRAL && !(b instanceof Hunger)) b.detach(); Barkskin bk = h.buff( Barkskin.class ); if (bk != null) bk.detach();
			h.HP = h.HT / 3; Hunger hu = Buff.affect( h, Hunger.class ); hu.affectHunger( -350 ); int hp = h.HP, hun = hu.hunger(); Buff.affect( h, Burning.class ).reignite( h ); Buff.affect( h, Weakness.class, 20f ); Buff.affect( h, Vertigo.class, 20f ); Buff.affect( h, Blindness.class, 20f ); Buff.affect( h, Chill.class, 5f ); Buff.affect( h, Slow.class, 9f ); Buff.affect( h, Ooze.class ).set( 9 ); Buff.affect( h, Poison.class ).set( 9 ); Buff.affect( h, Bleeding.class ).set( 5 );
			String b0 = buffsOf( h ); Field cd = Actor.class.getDeclaredField( "time" ); cd.setAccessible( true ); float before = cd.getFloat( h ); if (got != null) got.execute( h, com.shatteredpixel.shatteredpixeldungeon.items.food.Food.AC_EAT ); float spent = cd.getFloat( h ) - before; maHp.put( p.getClass(), 1f ); String gone = ""; for (String z : b0.trim().split( " " )) if (!buffsOf( h ).contains( z )) gone += " " + z; String neu = ""; for (Buff b : h.buffs()) if (b.type == Buff.buffType.POSITIVE || b instanceof Barkskin) neu += " " + b.name();
			check( ok && got != null && hu.hunger() < hun, p.name() + " " + p.value() + "코인 체력+" + (h.HP - hp) + " 배고픔-" + (hun - hu.hunger()) + " 턴 " + spent + " 얻음" + neu + " 방어막 " + h.shielding() + " 없앰" + gone ); if (got != null) got.detachAll( h.belongings.backpack ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type != Buff.buffType.NEUTRAL && !(b instanceof Hunger)) b.detach(); h.HP = h.HT; waitUntil = System.currentTimeMillis() + 900; return; }
		//편의점 (12-28 새벽): 갈래 아홉의 메뉴판, 1+1·2+1 행사, 생활용품 하나씩 쓰기
		if (maS == ++k){ com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( S[0] ); ArrayList<String> cs = c.categories(); if (maI == 0 && maPhase == 0){ String r = ""; for (String q : cs) r += " " + c.catName( q ) + c.ofCat( q ).size(); int o = 0, t = 0; for (int d : c.deals){ if (d == 1) o++; if (d == 4) t++; } check( cs.size() == 9 && c.size() >= 75 && o == 2 && t == 4, "편의점 상품 " + c.size() + "가지:" + r + " 1+1 " + o + " 2+1 " + t ); }
			if (maI >= cs.size()){ maI = 0; return; } if (maPhase == 0){ closeAll(); c.openShop( cs.get( maI ) ); maPhase = 1; } else { snap( "conv_" + cs.get( maI ) ); maPhase = 0; maI++; } maS--; return; }
		if (maS == ++k){ com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( S[0] ); com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.give( 9000 ); int i2 = -1; for (int i = 0; i < c.size(); i++) if (c.deal( i ) == 4) i2 = i; Item p = c.item( i2 ); int have = h.belongings.getItem( p.getClass() ) == null ? 0 : h.belongings.getItem( p.getClass() ).quantity(), left = c.count( i2 ), coin = com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count(); boolean ok = left < 2 || c.buy( i2, 2 ); check( ok && (left < 2 || h.belongings.getItem( p.getClass() ).quantity() == have + 3 && coin - com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count() == 2 * c.price( i2 )), "2+1 " + p.name() + " 둘 값에 셋, 남은 재고 " + left + "→" + c.count( i2 ) );
			for (int i = 0; i < c.size(); i++) if (c.cat( i ).equals( "goods" )){ Item g = c.item( i ); if (g.getClass().getName().contains( "Lighter" )) continue; boolean b2 = c.buy( i, 1 ); Item got = h.belongings.getItem( g.getClass() ); Buff.affect( h, Ooze.class ).set( 9 ); Buff.affect( h, Blindness.class, 20f ); String b0 = buffsOf( h ); int c0 = com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count(); if (got != null) got.execute( h, "USE" ); check( b2 && got != null && !(g.name() + g.desc() + Messages.get( g, "discover_hint" )).contains( "!!!" ), g.name() + " " + g.value() + "코인 전 [" + b0 + "] 뒤 [" + buffsOf( h ) + "] 코인 " + (com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count() - c0) ); }
			float ev = 0; for (int i = 0; i < 4000; i++){ com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.ScratchTicket z = new com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.ScratchTicket(); int c0 = com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count(); Method ap = z.getClass().getDeclaredMethod( "apply", Hero.class ); ap.setAccessible( true ); ap.invoke( z, h ); ev += com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count() - c0; } log( "FOODS 복권 4000장 평균 " + ev / 4000 + " (산 값 " + com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper.sellPrice( new com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.ScratchTicket() ) + ")" ); h.HP = h.HT; for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE) b.detach(); return; }
		//햄버거 세트: 메뉴판·세트 창·버거에서 세트로, 결제하면 셋이 따로 들어오고 재고가 하나씩 줄어듦
		if (maS == ++k){ keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.BURGER ).openShop( null ); return; }
		if (maS == ++k){ snap( "burger" ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.BURGER ); com.shatteredpixel.shatteredpixeldungeon.windows.WndModernShop w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndModernShop( c, null, 0 ); GameScene.show( w ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndModernBuy( c, c.setBurger( 1 ), w ) ); return; }
		if (maS == ++k){ shot( "buyburger", 1 ); coinFits( "햄버거 사기" ); tap( "세트로 주문" ); return; }
		if (maS == ++k){ shot( "set", 1 ); coinFits( "세트 창" ); check( top() instanceof com.shatteredpixel.shatteredpixeldungeon.windows.WndBurgerSet, "세트 창 " + what() ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.BURGER ); int bi = c.setBurger( 1 ), si = c.ofCat( "side" ).get( 1 ), di = c.ofCat( "drink" ).get( 2 ); int b0 = c.count( bi ), s0 = c.count( si ), d0 = c.count( di ), coin = com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count(), apart = c.price( bi ) + c.price( si ) + c.price( di ); boolean ok = c.buySet( bi, si, di, 1 ); check( ok && c.count( bi ) == b0 - 1 && c.count( si ) == s0 - 1 && c.count( di ) == d0 - 1 && h.belongings.getItem( c.item( bi ).getClass() ) != null && h.belongings.getItem( c.item( si ).getClass() ) != null && h.belongings.getItem( c.item( di ).getClass() ) != null, "세트 결제 " + c.item( bi ).name() + "+" + c.item( si ).name() + "+" + c.item( di ).name() + " 따로 " + apart + " → " + (coin - com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin.count()) + " 코인" ); closeAll(); return; }
		if (maS == ++k){ Gdx.graphics.setWindowedMode( 2000, 900 ); waitUntil += 4500; return; }
		if (maS == ++k){ keeper( S[0] ).openShop( null ); return; }
		if (maS == ++k){ snap( "conv_wide" ); com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk c = keeper( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk.Shop.BURGER ); com.shatteredpixel.shatteredpixeldungeon.windows.WndModernShop w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndModernShop( c, null, 0 ); GameScene.show( w ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBurgerSet( c, c.setBurger( 0 ), w ) ); return; }
		if (maS == ++k){ snap( "set_wide" ); Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4500; return; }
		if (maS == ++k){ info( new com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.Battery() ); return; }
		if (maS == ++k){ snap( "info_goods" ); int x0 = h.pos % l.width(), y0 = h.pos / l.width(), n = 0; Class[] D = { com.shatteredpixel.shatteredpixeldungeon.items.modern.Hamburger.class, com.shatteredpixel.shatteredpixeldungeon.items.modern.FriedChicken.class, com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.BaconTomatoSkewer.class, com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.CutletBox.class, com.shatteredpixel.shatteredpixeldungeon.items.modern.Watermelon.class, com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.Lighter.class }; for (int nb : PathFinder.NEIGHBOURS8) if (n < D.length && l.passable[h.pos + nb] && l.heaps.get( h.pos + nb ) == null) l.drop( (Item) Reflection.newInstance( D[n++] ), h.pos + nb ); waitUntil += 1500; return; }
		if (maS == ++k){ shot( "ground", 1 ); return; }
		if (maS == ++k){ com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.Lighter z = new com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.Lighter(); z.quantity( 2 ).collect(); z = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods.Lighter.class ); z.execute( h, "USE" ); GameScene.cancelCellSelector(); Field f = z.getClass().getDeclaredField( "spot" ); f.setAccessible( true ); com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector.Listener q = (com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector.Listener) f.get( z ); int n0 = z.quantity(); q.onSelect( h.pos + 3 ); int n1 = z.quantity(); int to = -1; for (int nb : PathFinder.NEIGHBOURS8) if (l.passable[h.pos + nb]) to = h.pos + nb; q.onSelect( to ); com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob b = l.blobs.get( com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ); check( n0 == 2 && n1 == 2 && z.quantity() == 1 && b != null && b.volume > 0, "라이터: 먼 칸 " + n1 + "개, 옆 칸 " + z.quantity() + "개 불 " + (b == null ? 0 : b.volume) ); com.watabou.utils.Bundle bd = new com.watabou.utils.Bundle(); bd.put( "a", new com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.BaconTomatoSkewer() ); com.watabou.utils.Bundle old = com.watabou.utils.Bundle.read( new java.io.ByteArrayInputStream( bd.toString().replace( "BaconTomatoSkewer", "HeartSkewer" ).getBytes( "UTF-8" ) ) ); check( old.get( "a" ) instanceof com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.BaconTomatoSkewer, "예전 저장의 염통꼬치 → " + old.get( "a" ) ); return; }
		if (maS == ++k){ int n = 0; for (Class c : maHp.keySet()){ if (n++ < 20) ((Item) Reflection.newInstance( c )).collect(); } show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndBag( h.belongings.backpack ) ); return; }
		if (maS == ++k){ snap( "bag" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.JellyBeans() ); return; }
		if (maS == ++k){ snap( "info" ); info( new com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.PajeonKit() ); return; }
		if (maS == ++k){ snap( "info2" ); return; }
		log( "FOODS 문제 " + pBad ); finishAll();
	}
	int maPhase = 0; String maLeft = ""; ArrayList<Integer> maCells = new ArrayList<>(); ArrayList<String> maNames = new ArrayList<>();
	static boolean ItemSpriteSheet_isMarket( int img ){ return img / 16 >= 57 && img / 16 <= 58; }
	void evoStep( Hero h ) throws Exception {
		lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		h.HP = h.HT; if (resting( h )) return;
		waitUntil = System.currentTimeMillis() + 900; pw++; int k = 0; slow = 0.6f;
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (pw == ++k){ h.lvl = 28; h.updateHT( true ); h.HP = h.HT; h.STR = 20; arena( h ); clear( h, -4, 0 );
			Field ef = TamerPartner.class.getDeclaredField( "EVOLUTIONS" ); ef.setAccessible( true ); HashMap<Class, ArrayList<TamerPartner.Evolution>> all = (HashMap) ef.get( null );
			Field wf = Window.class.getDeclaredField( "width" ), hf = Window.class.getDeclaredField( "height" ); wf.setAccessible( true ); hf.setAccessible( true ); TreeMap<String, String> bad2 = new TreeMap<>(); int tall = 0, n = 0;
			Class[] sewer = { Rat.class, Snake.class, Gnoll.class, Crab.class, Slime.class, CausticSlime.class };
			Class[] one = { Skeleton.class, Thief.class, DM100.class, Guard.class, Bat.class, Brute.class, Shaman.RedShaman.class, Shaman.BlueShaman.class, Shaman.PurpleShaman.class, Spinner.class, DM200.class, GnollScout.class, GnollJavelineer.class, ScrapGnoll.class, GnollCenturion.class, BloodPriest.class, BloodSpider.class, CastleKnight.class, VampireBride.class,
				CrystalVeinMobs.CrystalBat.class, CrystalVeinMobs.CrystalBrute.class, CrystalVeinMobs.CrystalRedShaman.class, CrystalVeinMobs.CrystalBlueShaman.class, CrystalVeinMobs.CrystalPurpleShaman.class, CrystalVeinMobs.CrystalSpinner.class, CrystalVeinMobs.CrystalDM200.class };
			for (Class c : sewer) check( all.get( c ) != null && all.get( c ).size() == 2 && all.get( c ).get( 0 ).level == all.get( c ).get( 1 ).level, "하수구 두 갈래 " + c.getSimpleName() );
			for (Class c : one) check( all.get( c ) != null && all.get( c ).size() == 1, "한 갈래 " + c.getSimpleName() );
			for (Class c : all.keySet()) for (TamerPartner.Evolution e : all.get( c )){
				Mob a = TamerPartner.create( c, e.level > 22 ? 28 : 22, 800 + n++, null, false, null ); tc().stored.add( a ); String was = a.name() + " " + evStat( a ); int ht0 = a.HT; TamerPartner.Bond b = TamerPartner.bond( a );
				int lv = b.level; b.level = e.level - 1; boolean early = TamerPartner.canEvolve( a, e ); b.level = lv; b.exp = 7; b.skills.add( TamerPartner.speciesOf( a ).uniques[0] );
				Window w0 = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tc(), a ); fits( w0, wf.getInt( w0 ), hf.getInt( w0 ), "전 " + a.name(), bad2 ); tall = Math.max( tall, hf.getInt( w0 ) ); w0.destroy();
				Mob m = tc().evolve( a, e ); if (m == null){ check( false, "진화 안 됨 " + c.getSimpleName() + "→" + e.to.getSimpleName() ); continue; }
				TamerPartner.Bond nb = TamerPartner.bond( m ); TamerPartner.Skill t = TamerPartner.traitOf( e.to ); String tx1 = m.name() + m.description() + (t == null ? "" : t.title() + t.desc());
				Bundle bd = new Bundle(); bd.put( "m", m ); Mob r = (Mob) bd.get( "m" ); TamerPartner.Bond rb = TamerPartner.bond( r );
				boolean ok = !early && m.getClass() == e.to && nb.level == lv && nb.exp == 7 && nb.skills.size() == 1 && (t == null ? !e.to.getName().contains( "Evolved" ) : nb.has( t )) && m.HT >= ht0 && !tx1.contains( "NO TEXT" ) && r.getClass() == e.to && rb != null && r.HT == m.HT && rb.level == lv && (t == null || rb.has( t )) && TamerPartner.evolutionsOf( m ).isEmpty() == !all.containsKey( e.to );
				Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tc(), m ); fits( w, wf.getInt( w ), hf.getInt( w ), "후 " + m.name(), bad2 ); tall = Math.max( tall, hf.getInt( w ) ); w.destroy();
				check( ok, "Lv" + e.level + " " + was + " → " + m.name() + " " + evStat( m ) + " ★" + (t == null ? "-" : t.title()) + " " + TamerPartner.speciesOf( m ) + "/" + TamerPartner.activeOf( m ) );
				if (e.to.getName().contains( "Evolved" ) && !evTo.contains( e.to )){ evFrom.add( c ); evTo.add( e.to ); }
				tc().stored.remove( m );
			}
			log( "EVO 새 모습 " + evTo.size() + "종, 창 가장 높이 " + tall + "/" + PixelScene.uiCamera.height + " 넘침 " + bad2 ); return; }
		//고르는 창: 레벨이 모자랄 때, 될 때, 정보 창, 진화
		if (pw == ++k){ tc().stored.clear(); Mob a = TamerPartner.create( Rat.class, 3, 901, null, false, null ), b = TamerPartner.create( Snake.class, 9, 902, null, false, null ), c = TamerPartner.create( Skeleton.class, 13, 903, null, false, null ); tc().stored.add( a ); tc().stored.add( b ); tc().stored.add( c ); open( tc(), a ); return; }
		if (pw == ++k){ shot( "rat3", 1 ); coinFits( "쥐 3" ); tap( "두 갈래 진화" ); return; }
		if (pw == ++k){ snap( "rat3menu" ); open( tc(), tc().stored.get( 1 ) ); return; }
		if (pw == ++k){ shot( "snake9", 1 ); tap( "진화 방향 선택" ); return; }
		if (pw == ++k || pw == ++k){ snap( pw == k && evI == 0 ? "snakemenu" : "info" ); evI = 1; com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tc(), tc().stored.get( 1 ) ); GameScene.show( w ); evMenu( w, tc().stored.get( 1 ) ); Window q = top(); Method m = q.getClass().getDeclaredMethod( "onInfo", int.class ); m.setAccessible( true ); m.invoke( q, pw % 2 ); return; }
		if (pw == ++k){ snap( "info2" ); com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tc(), tc().stored.get( 1 ) ); GameScene.show( w ); evMenu( w, tc().stored.get( 1 ) ); opt( 0 ); return; }
		if (pw == ++k){ check( tc().stored.get( 1 ) instanceof EvolvedMobs.Cobra && top() == null, "고르기 → " + tc().stored.get( 1 ).name() + " 열린 창 " + what() ); open( tc(), tc().stored.get( 1 ) ); return; }
		if (pw == ++k){ snap( "cobrawnd" ); com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.WndPartner( tc(), tc().stored.get( 2 ) ); GameScene.show( w ); evMenu( w, tc().stored.get( 2 ) ); return; }
		if (pw == ++k){ snap( "skelmenu" ); evI = 0; return; }
		//그림: 열둘씩 세워 놓고 대기·걷기·공격·쓰러짐
		if (pw == ++k){ clear( h, 0, 1 ); for (int i = 0; i < 12 && evI + i < evTo.size(); i++){ Mob m = (Mob) Reflection.newInstance( evTo.get( evI + i ) ); put( m, -4 + (i % 4) * 3, -3 + (i / 4) * 3, 50, false ); } Dungeon.observe(); com.watabou.noosa.Camera.main.zoom( 5 ); return; }
		if (pw == ++k){ shot( "gal" + evI + "_idle", 1 ); for (Mob m : Dungeon.level.mobs) m.sprite.play( (com.watabou.noosa.MovieClip.Animation) anim( m, "attack" ) ); waitUntil -= 780; return; }
		if (pw == ++k){ shot( "gal" + evI + "_atk", 1 ); for (Mob m : Dungeon.level.mobs) m.sprite.play( (com.watabou.noosa.MovieClip.Animation) anim( m, "run" ), true ); waitUntil -= 600; return; }
		if (pw == ++k){ shot( "gal" + evI + "_run", 1 ); evI += 12; if (evI < evTo.size()) pw -= 4; else evI = 0; return; }
		//능력: 정해진 만큼 때리고 맞아 보며 효과가 몇 번 나오는지
		if (pw == ++k){ clear( h, -4, 0 ); evProbe( h, evTo.get( evI ) ); waitUntil -= 700; if (++evI < evTo.size()) pw--; else evI = 0; return; }
		//실제 전투: 동료 하나와 적 셋
		if (pw == ++k){ clear( h, -5, 0 ); tc().stored.clear(); evM = TamerPartner.create( evFrom.get( evI ), 22, 950 + evI, null, false, null ); tc().stored.add( evM ); for (TamerPartner.Evolution e : TamerPartner.evolutionsOf( evM )) if (e.to == evTo.get( evI )){ evM = tc().evolve( evM, e ); break; } tc().stored.remove( evM ); evM.pos = at( -2, 0 ); evM.state = evM.WANDERING; GameScene.add( evM );
			for (int i = 0; i < 3; i++){ Mob g = put( new Brute(), 2 + i, i - 1, 90, true ); g.aggro( evM ); } Dungeon.observe(); if (evTo.get( evI ).getSimpleName().matches( "Cobra|GnollArcher|JavelinCaptain|SpiderQueen|DM150|CrystalHighShaman|BloodBishop" )) film( "fight_" + evTo.get( evI ).getSimpleName(), 5 ); restLeft = 11; h.HP = h.HT; return; }
		if (pw == ++k){ live = 0; shot( "fight" + evI, 1 ); String who = evTo.get( evI ).getSimpleName(); log( "FIGHT " + who + " 동료 " + (tc().stored.contains( evM ) ? "쓰러짐" : evM.HP + "/" + evM.HT + buffsOf( evM )) + all() ); evBad += tc().stored.contains( evM ) ? " " + who : ""; if (++evI < evTo.size()) pw -= 2; return; }
		if (pw == ++k){ log( "EVO 쓰러진 동료:" + evBad + " / 문제 " + pBad ); finishAll(); }
	}
	static Object anim( Mob m, String n ) throws Exception { Field f = com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.class.getDeclaredField( n ); f.setAccessible( true ); return f.get( m.sprite ); }
	void evMenu( Window from, Mob m ) throws Exception { Method q = com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.class.getDeclaredMethod( "evolveMenu", com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.class, Mob.class, ArrayList.class, Window.class ); q.setAccessible( true ); q.invoke( null, tc(), m, TamerPartner.evolutionsOf( m ), from ); }
	static void tally( TreeMap<String, Integer> t, String who, Char c ){ for (Buff b : c.buffs()) if (!(b instanceof TamerPartner.Bond) && !b.getClass().getSimpleName().isEmpty()){ String q = who + b.getClass().getSimpleName(); t.put( q, (t.containsKey( q ) ? t.get( q ) : 0) + 1 ); } }
	static void strip( Char c ){ for (Buff b : c.buffs().toArray( new Buff[0] )) if (!(b instanceof TamerPartner.Bond)) b.detach(); }
	void evProbe( Hero h, Class cls ) throws Exception {
		Class from = evFrom.get( evTo.indexOf( cls ) ); tc().stored.clear(); Mob m = TamerPartner.create( from, 22, 940, null, false, null ); tc().stored.add( m ); for (TamerPartner.Evolution e : TamerPartner.evolutionsOf( m )) if (e.to == cls){ m = tc().evolve( m, e ); break; }
		tc().stored.remove( m ); m.pos = at( -1, 0 ); m.state = m.WANDERING; GameScene.add( m ); TamerPartner.Bond b = TamerPartner.bond( m ); Mob a = put( new Rat(), 0, 0, 100000, false ), c = put( new Rat(), 1, 0, 100000, false ); Dungeon.observe(); m.fieldOfView = new boolean[Dungeon.level.length()]; Arrays.fill( m.fieldOfView, true ); m.aggro( a ); m.state = m.HUNTING;
		Method act = TamerPartner.Bond.class.getDeclaredMethod( "act" ); act.setAccessible( true ); TreeMap<String, Integer> t = new TreeMap<>(); float base = avgDmg( m ); long sum = 0; int hits = 0, hp0 = m.HP;
		for (int i = 0; i < 60; i++){ int was = a.HP; String q = cls.getSimpleName(); if (q.equals( "GuardCaptain" )) Buff.prolong( a, Cripple.class, 5f ); if (q.matches( "GnollAssassin|DM150|CrystalHighShaman" )){ m.aggro( null ); for (int z = 0; z < (q.startsWith( "Crystal" ) ? 12 : 3); z++){ if (q.startsWith( "Gnoll" ) && i % 2 == 0) m.pos = at( -1, z % 2 ); act.invoke( b ); } m.pos = at( -1, 0 ); if (q.startsWith( "Gnoll" ) && i % 2 == 0) act.invoke( b ); m.aggro( a ); } m.attack( a ); if (a.HP < was){ hits++; sum += was - a.HP; } tally( t, "적:", a ); tally( t, "옆:", c ); if (i % 2 == 1) strip( a ); strip( c ); }
		int pre = a.HP; m.HP = m.HT / 2; TreeMap<String, Integer> s = new TreeMap<>(); for (int i = 0; i < 40; i++){ m.HP = m.HT; a.aggro( m ); a.state = a.HUNTING; m.aggro( a ); m.state = m.HUNTING; a.attack( m ); tally( s, "나:", m ); tally( s, "적:", a ); strip( a ); strip( m ); } int back = pre - a.HP;
		a.pos = at( 2, 0 ); a.sprite.place( a.pos ); c.pos = at( 3, 0 ); c.sprite.place( c.pos ); m.aggro( a ); m.HP = Math.round( m.HT * 0.2f ); h.HP = h.HT / 4; Buff.affect( a, Bleeding.class ).set( 5 ); int mh = m.HP, hh = h.HP, ah = a.HP; TreeMap<String, Integer> u = new TreeMap<>(); for (int i = 0; i < 12; i++){ m.pos = at( -1, i % 2 ); m.state = m.HUNTING; act.invoke( b ); tally( u, "나:", m ); tally( u, "적:", a ); } String tick = "나 " + mh + "→" + m.HP + " 영웅 " + hh + "→" + h.HP + " 적 -" + (ah - a.HP); m.pos = at( -1, 0 ); h.HP = h.HT;
		strip( a ); strip( c ); strip( m ); m.HP = m.HT / 2; int cw = c.HP; a.pos = at( 0, 0 ); c.pos = at( 1, 0 ); int mobs0 = Dungeon.level.mobs.size(); a.HT = 100; a.HP = 24; for (int i = 0; i < 30 && a.isAlive(); i++) m.attack( a ); String kill = "처치=" + !a.isAlive() + " 나 " + m.HT / 2 + "→" + m.HP + buffsOf( m ) + " 옆 -" + (cw - c.HP) + buffsOf( c ) + " 몹 " + mobs0 + "→" + Dungeon.level.mobs.size();
		m.HP = m.HT * 6 / 10; int q0 = m.HP; m.damage( Math.max( 2, m.HT / 5 ), c ); String dmg = "한 방 " + Math.max( 2, m.HT / 5 ) + "→" + (q0 - m.HP) + buffsOf( m ); int hq = h.HP; h.pos = at( -2, 0 ); h.damage( 20, c ); String hd = "영웅 20→" + (hq - h.HP); h.HP = h.HT;
		log( "PROBE " + m.name() + " [" + b.innate().title() + "] 적중 " + hits + "/60 평균 " + Math.round( sum * 10f / Math.max( 1, hits ) ) / 10f + " (기본 " + Math.round( base * 10 ) / 10f + ") " + t + " ‖ 맞을 때 40번: 되돌림 " + back + " " + s + " ‖ 12턴 " + tick + " " + u + " ‖ " + kill + " ‖ " + dmg + " " + hd );
	}
	void tamerArtsStep( Hero h ) throws Exception {
		lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (resting( h )) return;
		waitUntil = System.currentTimeMillis() + 900; pw++; int k = 0; slow = 0.6f; com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility[] ab = HeroClass.TAMER.armorAbilities();
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (pw == ++k){ h.lvl = 24; h.updateHT( true ); h.HP = h.HT; h.STR = 20; arena( h ); clear( h, -3, 0 ); int n = 0; for (Class c : new Class[]{ Gnoll.class, Crab.class, Bat.class, Brute.class, Skeleton.class }){ Mob m = TamerPartner.create( c, 22, 700 + n++, null, false, null ); tc().stored.add( m ); } String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility a : ab) r += " " + a.name(); log( "TARTS 능력" + r + " 동료 " + tc().count() + "/" + tc().slots() ); return; }
		//맹수 기승: 나와 있는 놀에 올라탐
		if (pw == ++k){ tc().summon( tc().stored.get( 1 ) ); return; }
		if (pw == ++k){ arm( h, ab[0], 2 ); put( new Rat(), -2, 1, 400, true ); film( "ride", 10 ); pw0 = "" + h.speed(); art( h, -1 ); return; }
		if (pw == ++k){ Mob m = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.mount( h ); check( m != null && tc().stored.contains( m ) && h.speed() > Float.parseFloat( pw0 ) * 1.4f, "기승: 탈것 " + m + " 속도 " + pw0 + "→" + h.speed() + " 충전 " + cloth.charge + all() ); shot( "riding", 1 ); if (m != null){ int a = h.HP, b = m.HP; h.damage( 25, new Rat() ); check( h.HP == a && m.HP == b - 25, "기승: 대신 맞음 영웅 " + a + "→" + h.HP + " 탈것 " + b + "→" + m.HP ); } return; }
		if (pw >= k + 1 && pw <= k + 4){ int q = pw - k; h.handle( at( -3 + q * 2 - 1, -1 ) ); h.next(); waitUntil -= 300; if (q == 2) shot( "ridemove", 1 ); return; } k += 4;
		if (pw == ++k){ live = 0; shot( "riding", 2 ); log( "TARTS 달린 뒤 영웅 " + xy( h.pos ) + buffsOf( h ) + all() ); info( cloth ); return; }
		if (pw == ++k){ snap( "armor" ); reload(); return; }
		if (pw == ++k){ cloth = (com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor) h.belongings.armor; arenaZoom(); Mob m = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.mount( h ); check( m != null, "기승: 저장 뒤 " + m + buffsOf( h ) ); return; }
		if (pw == ++k){ shot( "ride_reload", 1 ); Mob m = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.mount( h ); if (m != null){ cloth.charge = 100; art( h, -1 ); check( cloth.charge == 100, "기승: 내리기는 공짜 " + cloth.charge ); } return; }
		if (pw == ++k){ shot( "dismount", 1 ); check( TamerPartner.activePartners().size() == 1 && h.sprite.y > 0, "기승: 내린 뒤 나와 있는 동료 " + TamerPartner.activePartners().size() + all() ); for (Mob m : TamerPartner.activePartners()) tc().stow( m ); clear( h, -4, 0 ); arm( h, ab[0], 0 ); Mob best = null; for (Mob m : tc().stored) if (m instanceof Bat){ best = m; } for (Mob m : tc().stored) if (m != best) m.HP = 1; art( h, -1 ); return; }
		if (pw == ++k){ Mob m = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.mount( h ); shot( "ride_bat", 1 ); check( m instanceof Bat && h.flying, "기승: 박쥐는 날아다님 " + h.flying ); if (m != null){ h.damage( m.HP + 7, new Rat() ); check( !h.flying && m.HP == 0 && h.buffs( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.Riding.class ).isEmpty(), "기승: 탈것이 쓰러지면 내림 영웅 " + h.HP + "/" + h.HT + " 탈것 " + m.HP + " 날기 " + h.flying ); } for (Mob q : tc().stored) q.HP = q.HT; return; }
		//짐승 떼의 질주
		if (pw == ++k){ clear( h, -4, 0 ); arm( h, ab[1], 2 ); for (int i = 0; i < 3; i++) put( new Rat(), 0 + i, i - 1, 2000, false ); pw0 = xy( h.pos ); film( "stampede", 14 ); art( h, at( 3, 0 ) ); waitUntil += 1500; return; }
		if (pw == ++k){ live = 0; int hit = 0; for (Mob m : Dungeon.level.mobs) if (m instanceof Rat && m.HP < 2000) hit++; check( hit == 3 && !xy( h.pos ).equals( pw0 ) && h.ready, "질주: 맞은 적 " + hit + " 영웅 " + pw0 + "→" + xy( h.pos ) + " 충전 " + cloth.charge + all() ); return; }
		if (pw == ++k){ clear( h, 0, 3 ); arm( h, ab[1], 0 ); put( new Rat(), 0, 0, 2000, false ); film( "stampedeup", 10 ); art( h, at( 0, -3 ) ); waitUntil += 1500; return; }
		//사냥 개시: 놀을 사냥감으로
		if (pw == ++k){ live = 0; log( "TARTS 위로 질주" + all() ); clear( h, -4, 0 ); arm( h, ab[2], 2 ); while (tc().count() >= tc().slots()) tc().stored.remove( 0 ); tc().summon( tc().stored.get( 0 ) ); return; }
		if (pw == ++k){ tc().summon( tc().stored.get( 0 ) ); return; }
		if (pw == ++k){ Mob g = put( new Gnoll(), 3, 0, 3000, true ); pw0 = "" + tc().count(); Dungeon.observe(); film( "hunt", 12 ); art( h, g.pos ); waitUntil += 1500; return; }
		if (pw == ++k){ live = 0; Mob g = null; for (Mob m : Dungeon.level.mobs) if (m instanceof Gnoll && m.alignment == Char.Alignment.ENEMY) g = m; int near = 0; for (Mob m : TamerPartner.activePartners()) if (g != null && Dungeon.level.distance( m.pos, g.pos ) <= 1) near++; shot( "hunted", 1 ); check( g != null && g.HP < 3000 && near >= 1 && h.ready, "사냥: 사냥감 " + (g == null ? "없음" : g.HP + buffsOf( g )) + " 곁의 동료 " + near + all() ); float c0 = cloth.charge; if (g != null){ g.HP = 1; g.damage( 99, h ); } check( tc().count() == Integer.parseInt( pw0 ) + 1 && cloth.charge > c0, "사냥: 포획 " + pw0 + "→" + tc().count() + " 충전 " + c0 + "→" + cloth.charge ); pi = 0; return; }
		//설명 창과 특성
		if (pw == ++k){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoArmorAbility( HeroClass.TAMER, ab[pi] ) ); return; }
		if (pw == ++k){ snap( "ability" + pi ); if (++pi < 3) pw -= 2; return; }
		if (pw == ++k){ h.armorAbility = null; h.talents.get( 3 ).clear(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndChooseAbility( null, cloth, h ) ); return; }
		if (pw == ++k){ snap( "choose" ); arm( h, ab[1], 1 ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero(); show( w ); ((com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed) w).select( 1 ); return; }
		if (pw == ++k){ shot( "talents", 1 ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane q = scroll( top() ); if (q != null) q.scrollTo( 0, q.content().height() - q.height() ); return; }
		if (pw == ++k){ shot( "talents", 2 ); closeAll(); log( "TARTS 끝 문제 " + pBad ); finishAll(); }
	}
	void summonArtsStep( Hero h ) throws Exception {
		lastReal = System.currentTimeMillis(); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (resting( h )) return;
		waitUntil = System.currentTimeMillis() + 900; pw++; int k = 0; slow = 0.6f; com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility[] ab = HeroClass.TAMER.armorAbilities(); com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome tm = com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.held( h );
		if (pw == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); waitUntil += 4000; return; }
		if (pw == ++k){ h.lvl = 24; h.updateHT( true ); h.HP = h.HT; h.STR = 20; arena( h ); clear( h, -4, 0 ); int n = 0; for (int st : new int[]{ 1, 2, 3, 4, 5 }){ Mob m = TamerPartner.create( SummonMob.random( st ), 22, 700 + n++, null, false, null ); m.buff( TamerPartner.Bond.class ).stars = st; m.buff( TamerPartner.Bond.class ).refreshHT(); m.HP = m.HT; tc().stored.add( m ); } String r = ""; for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility a : ab) r += " " + a.name(); log( "SARTS 능력" + r + " 소환수 " + tc().count() ); return; }
		//이차원의 문
		if (pw == ++k){ arm( h, ab[0], 2 ); put( new Rat(), 3, 1, 5000, false ); put( new Rat(), 3, -2, 5000, false ); for (Mob m : Dungeon.level.mobs) if (m instanceof Rat) m.state = m.WANDERING; Mob q = null; for (Mob m : Dungeon.level.mobs){ m.paralysed = 1; } film( "gate", 20 ); art( h, at( 0, 0 ) ); return; }
		if (pw == ++k){ check( h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.DimensionGate.OpenGate.class ) != null, "문: 열림" + buffsOf( h ) + all() ); shot( "gate_on", 1 ); restLeft = 1; return; }
		if (pw == ++k){ h.rest( false ); h.next(); waitUntil += 500; return; }
		if (pw == ++k){ live = 0; shot( "gate_on", 2 ); h.rest( false ); h.next(); return; }
		if (pw == ++k){ reload(); return; }
		if (pw == ++k){ arenaZoom(); shot( "gate_reload", 1 ); check( h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.DimensionGate.OpenGate.class ) != null, "문: 저장 뒤 유지" + buffsOf( h ) ); for (Mob m : Dungeon.level.mobs) m.paralysed = 1; restLeft = 8; return; }
		if (pw == ++k){ cloth = (com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor) h.belongings.armor; int hurt = 0; for (Mob m : Dungeon.level.mobs) if (m instanceof Rat && m.HP < 5000) hurt++; shot( "gate_off", 1 ); check( h.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.DimensionGate.OpenGate.class ) == null && hurt > 0, "문: 닫힘, 맞은 적 " + hurt + all() ); return; }
		//강제 계약
		if (pw == ++k){ clear( h, -3, 0 ); arm( h, ab[1], 2 ); Mob g = put( new Gnoll(), 1, 0, 100, true ); put( new Crab(), 3, 1, 300, true ); art( h, g.pos ); check( cloth.charge == 100, "계약: 팔팔한 적은 안 됨 " + cloth.charge ); g.HP = 60; pw0 = tm.crystals( 1 ) + ""; film( "pact", 9 ); art( h, g.pos ); return; }
		if (pw == ++k){ Mob g = find( Gnoll.class ); check( g != null && g.alignment == Char.Alignment.ALLY && g.HP > 60, "계약: 맺음" + all() ); shot( "pact_on", 1 ); restLeft = 3; return; }
		if (pw == ++k){ live = 0; log( "SARTS 계약 세 턴 뒤" + all() ); restLeft = 24; return; }
		if (pw == ++k){ h.HP = h.HT; check( find( Gnoll.class ) == null && tm.crystals( 1 ) > Integer.parseInt( pw0 ), "계약: 끝나고 결정 " + pw0 + "→" + tm.crystals( 1 ) + all() ); return; }
		//전설 현현: 특성 없이 하나, 특성 셋이면 고르는 창
		if (pw == ++k){ clear( h, -2, 0 ); arm( h, ab[2], 0 ); pw0 = tc().count() + ""; put( new Rat(), 2, 0, 3000, true ); film( "legend", 14 ); art( h, -1 ); waitUntil += 1500; return; }
		if (pw == ++k){ Mob s = find( SummonMob.class ); check( s != null && s.alignment == Char.Alignment.ALLY && TamerPartner.activePartners().isEmpty() && Math.round( cloth.charge ) == 50, "전설: " + (s == null ? "없음" : s.name() + " " + s.HP + "/" + s.HT + " 레벨 " + TamerPartner.bond( s ).level + " 기술 " + TamerPartner.bond( s ).skills) + " 나와 있는 수 " + TamerPartner.activePartners().size() + " 충전 " + cloth.charge ); shot( "legend_on", 1 ); restLeft = 3; return; }
		if (pw == ++k){ live = 0; Mob s = find( SummonMob.class ); log( "SARTS 전설 세 턴 뒤" + all() ); if (s != null){ s.HP = 1; s.damage( 9999, new Rat() ); } check( find( SummonMob.class ) == null && tc().count() == Integer.parseInt( pw0 ), "전설: 쓰러져도 소환서에 안 들어감 " + pw0 + "→" + tc().count() ); return; }
		if (pw == ++k){ arm( h, ab[2], 3 ); art( h, -1 ); return; }
		if (pw == ++k){ shot( "legend_ask", 1 ); coinFits( "전설 고르기" ); opt( 1 ); waitUntil += 900; return; }
		if (pw == ++k){ check( find( SummonMob.class ) != null, "전설: 골라 부름" + all() ); restLeft = 20; return; }
		if (pw == ++k){ check( find( SummonMob.class ) == null, "전설: 시간이 지나 돌아감" + all() ); pi = 0; return; }
		if (pw == ++k){ GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoArmorAbility( HeroClass.TAMER, ab[pi] ) ); return; }
		if (pw == ++k){ snap( "ability" + pi ); if (++pi < 3) pw -= 2; return; }
		if (pw == ++k){ h.armorAbility = null; h.talents.get( 3 ).clear(); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndChooseAbility( null, cloth, h ) ); return; }
		if (pw == ++k){ snap( "choose" ); arm( h, ab[2], 1 ); Window w = new com.shatteredpixel.shatteredpixeldungeon.windows.WndHero(); show( w ); ((com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed) w).select( 1 ); return; }
		if (pw == ++k){ shot( "talents", 1 ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane q = scroll( top() ); if (q != null) q.scrollTo( 0, q.content().height() - q.height() ); return; }
		if (pw == ++k){ shot( "talents", 2 ); closeAll(); log( "SARTS 끝 문제 " + pBad ); finishAll(); }
	}
}
