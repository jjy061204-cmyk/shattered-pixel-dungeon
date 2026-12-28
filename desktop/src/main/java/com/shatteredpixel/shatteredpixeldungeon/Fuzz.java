package com.shatteredpixel.shatteredpixeldungeon;

import com.badlogic.gdx.*;
import com.badlogic.gdx.backends.lwjgl3.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC;
import com.shatteredpixel.shatteredpixeldungeon.items.*;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.Trap;
import com.shatteredpixel.shatteredpixeldungeon.messages.Languages;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Plant;
import com.shatteredpixel.shatteredpixeldungeon.scenes.*;
import com.shatteredpixel.shatteredpixeldungeon.ui.*;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.*;
import com.watabou.utils.Random;
import java.io.*;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.util.*;

//버그 찾기 봇: 직업·전직·갑옷 능력·특성·아이템·몬스터·층을 마구 섞어 사람처럼 눌러 보며 튕김·멈춤·깨진 문구·저장 어긋남을 찾음
//  Fuzz <일> <분> <씨앗>   일: play:<직업번호>:<조각> · boss:<조각>/<전체> · items:<조각>/<전체> · mobs:<조각>/<전체> · buffs:<조각>/<전체> · levels:<조각>/<전체> · mortal:<조각>
//  기록은 표준 출력. 'BUG 종류 | 요약' 줄이 문제이고 그 아래에 쌓인 자리와 바로 앞 동작이 붙음
public class Fuzz extends AutoPlay {

	static String job = "play:0:0", mode = "play"; static int part = 0, parts = 1, who = 0; static long endMs, seed; static java.util.Random rnd;
	static final Object[][] WHO = { { HeroClass.WARRIOR, false }, { HeroClass.MAGE, false }, { HeroClass.ROGUE, false }, { HeroClass.HUNTRESS, false }, { HeroClass.DUELIST, false }, { HeroClass.CLERIC, false },
		{ HeroClass.TAMER, false }, { HeroClass.GAMBLER, false }, { HeroClass.WARRIOR, true }, { HeroClass.MAGE, true }, { HeroClass.TAMER, true }, { HeroClass.GAMBLER, true },
		{ HeroClass.COLLECTOR, false }, { HeroClass.ELEMENTALIST, false }, { HeroClass.MAGIC_KNIGHT, false }, { HeroClass.VAMPIRE, false } };
	static int ri( int n ){ return n <= 0 ? 0 : rnd.nextInt( n ); }
	static <T> T any( List<T> l ){ return l.get( ri( l.size() ) ); }
	static boolean chance( int pct ){ return rnd.nextInt( 100 ) < pct; }

	public static void main( String[] a ){
		if (a.length > 0) job = a[0]; double min = a.length > 1 ? Double.parseDouble( a[1] ) : 5; seed = a.length > 2 ? Long.parseLong( a[2] ) * 31 + job.hashCode() : System.nanoTime();
		String[] p = job.split( ":" ); mode = p[0]; if (p.length > 1 && p[1].contains( "/" )){ part = Integer.parseInt( p[1].split( "/" )[0] ); parts = Integer.parseInt( p[1].split( "/" )[1] ); } else if (p.length > 1) who = Integer.parseInt( p[1] ); if (p.length > 2) part = Integer.parseInt( p[2] );
		rnd = new java.util.Random( seed ); endMs = System.currentTimeMillis() + (long) (min * 60000);
		System.out.println( "AP FUZZ " + job + " 씨앗 " + seed + " " + min + "분" );
		Game.version = "4.0.2"; Game.versionCode = 922;
		new File( "ap" ).mkdirs();
		String base = new File( "ap/save" ).getAbsolutePath() + "/";
		Lwjgl3ApplicationConfiguration cfg = new Lwjgl3ApplicationConfiguration();
		cfg.setPreferencesConfig( base, Files.FileType.Absolute );
		SPDSettings.set( new Lwjgl3Preferences( new Lwjgl3FileHandle( base + SPDSettings.DEFAULT_PREFS_FILE, Files.FileType.Absolute ) ) );
		FileUtils.setDefaultFileProperties( Files.FileType.Absolute, base );
		SPDSettings.intro( false ); if (!new File( "ap/save/cold.bin" ).exists()) SPDSettings.language( chance( 12 ) ? Languages.ENGLISH : Languages.KOREAN ); SPDSettings.challenges( 0 );
		wide = (seed & 3) == 3; cfg.setWindowedMode( wide ? 1200 : 405, wide ? 540 : 900 ); SPDSettings.put( SPDSettings.KEY_FULLSCREEN, false ); SPDSettings.scale( 3 ); SPDSettings.interfaceSize( 0 );
		cfg.disableAudio( true ); cfg.useVsync( false ); cfg.setForegroundFPS( 0 );
		new Lwjgl3Application( mode.matches( "mix|pick|brew|stack" ) ? new Mix() : new Fuzz(), cfg );
	}

	// ── 기록
	final ArrayDeque<String> hist = new ArrayDeque<>(); final HashMap<String, Integer> seenBug = new HashMap<>(); int acts, sessions, saves; final TreeMap<String, Integer> did = new TreeMap<>();
	void note( String s ){ synchronized (hist){ hist.addLast( s ); while (hist.size() > (mode.equals( "mix" ) ? 44 : 24)) hist.removeFirst(); } }
	String sname( Object o ){ return o == null ? "null" : o.getClass().getName().replaceAll( ".*\\.", "" ); }
	String where(){ try { Hero h = Dungeon.hero; return "층 " + Dungeon.depth + "/" + Dungeon.branch + " " + sname( Dungeon.level ) + " 도전 " + Dungeon.challenges + " 영웅 " + (h == null ? "-" : h.heroClass + (h.another ? "(어나더)" : "") + "/" + h.subClass + "/" + sname( h.armorAbility ) + " lv" + h.lvl + " HP" + h.HP + "/" + h.HT + " ready=" + h.ready); } catch (Throwable t){ return "?" + t; } }
	void bug( String kind, String sum, Throwable e ){
		String sig = kind + " | " + sum; if (e instanceof Diff) sum = e.toString(); else if (e != null){ Throwable c = e; while (c.getCause() != null) c = c.getCause(); sum = c.toString(); sig = kind + " | " + c.getClass().getSimpleName(); int n = 0; for (StackTraceElement s : c.getStackTrace()) if (s.getClassName().contains( "shatteredpixel" ) && !s.getClassName().contains( "Fuzz" ) && !s.getClassName().contains( "AutoPlay" ) && n++ < 3) sig += " @" + s.getClassName().replaceAll( ".*\\.", "" ) + "." + s.getMethodName() + ":" + s.getLineNumber(); }
		int n = seenBug.containsKey( sig ) ? seenBug.get( sig ) : 0; seenBug.put( sig, n + 1 ); if (n >= 2) return;
		StringBuilder b = new StringBuilder( "BUG " + sig + "\n   뜻 " + sum.replace( '\n', ' ' ) + "\n   " + where() + "\n   앞 동작" ); synchronized (hist){ for (String s : hist) b.append( "\n      " ).append( s ); }
		if (e != null && !(e instanceof Diff)){ StringWriter w = new StringWriter(); e.printStackTrace( new PrintWriter( w ) ); String[] l = w.toString().split( "\n" ); for (int i = 0; i < Math.min( 45, l.length ); i++) b.append( "\n   " ).append( l[i].trim() ); }
		log( b.toString() ); if (n == 0 && shots < 14 && Thread.currentThread() == main){ shots++; try { shot( "bug" + shots, 1 ); log( "   그림 bug" + shots + " " + sig ); } catch (Throwable t){ } }
	}
	static boolean wide; long sizeAt; void size( long now ){ int w = wide ? 1200 : 405, h = wide ? 540 : 900; if ((Gdx.graphics.getWidth() != w || Gdx.graphics.getHeight() != h) && now - sizeAt > 1500){ sizeAt = now; Gdx.graphics.setWindowedMode( w, h ); } }
	Thread main; int shots = 0;
	@Override String cur(){ return "fz"; }
	@Override protected void logException( Throwable tr ){ bug( "예외(게임이 적음)", "", tr ); }
	@Override public void create(){
		super.create(); main = Thread.currentThread();
		Thread.setDefaultUncaughtExceptionHandler( new Thread.UncaughtExceptionHandler(){ public void uncaughtException( Thread t, Throwable e ){ bug( "튕김 " + (t.getName().contains( "Actor" ) ? "차례" : "화면"), "", e ); fin( "튕김" ); } } );
		GLog.update.add( new Signal.Listener<String>(){ public boolean onSignal( String s ){ if (broken( s )) bug( "문구", s.trim(), null ); return false; } } );
	}
	void fin( String why ){ StringBuilder b = new StringBuilder( "END " + why + " 판 " + sessions + " 동작 " + acts + " 저장 " + saves + " 한 일 " + did ); for (Map.Entry<String, Integer> e : seenBug.entrySet()) b.append( "\n   합 " + e.getValue() + " " + e.getKey() ); log( b.toString() ); System.out.flush(); AutoPlay.stop( 0 ); }
	@Override void guard(){ final Thread m = Thread.currentThread(); Thread w = new Thread( "지킴이" ){ @Override public void run(){ while (true){ try { Thread.sleep( 2000 ); } catch (InterruptedException e){ return; } if (System.currentTimeMillis() - beatAt < 40000) continue;
		StringBuilder b = new StringBuilder(); String sig = ""; for (Map.Entry<Thread, StackTraceElement[]> e : Thread.getAllStackTraces().entrySet()) if (e.getKey() == m || e.getKey().getName().contains( "Actor" )){ b.append( "\n   " + e.getKey().getName() + " " + e.getKey().getState() ); int n = 0, k = 0; for (StackTraceElement q : e.getValue()){ if (n++ < 26) b.append( "\n     " ).append( q ); if (q.getClassName().contains( "shatteredpixel" ) && k++ < 2) sig += " @" + q.getClassName().replaceAll( ".*\\.", "" ) + "." + q.getMethodName(); } }
		bug( "얼어붙음(40초)", sig, null ); log( b.toString() ); fin( "얼어붙음" ); } } }; w.setDaemon( true ); w.start(); }
	@Override void monkey(){ }

	// ── 도움 함수
	static Object get( Object o, Class<?> c, String n ) throws Exception { Field f = c.getDeclaredField( n ); f.setAccessible( true ); return f.get( o ); }
	static void set( Object o, Class<?> c, String n, Object v ) throws Exception { Field f = c.getDeclaredField( n ); f.setAccessible( true ); f.set( o, v ); }
	@SuppressWarnings("unchecked") static ArrayList<Object> kids( Group g ) throws Exception { return new ArrayList<Object>( (ArrayList<Object>) get( g, Group.class, "members" ) ); }
	CellSelector sel() throws Exception { return (CellSelector) get( null, GameScene.class, "cellSelector" ); }
	boolean asking() throws Exception { CellSelector s = sel(); return s != null && s.listener != null && s.listener != get( null, GameScene.class, "defaultCellListener" ); }
	void buttons( Group g, ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.Button> out, StringBuilder text ) throws Exception { for (Object o : kids( g )){ if (o == null) continue; com.watabou.noosa.Gizmo z = (com.watabou.noosa.Gizmo) o; if (!z.exists || !z.visible) continue; if (o instanceof RenderedTextBlock){ String t = ((RenderedTextBlock) o).text(); if (t != null && text != null) text.append( t ).append( " ¶ " ); } else if (o instanceof com.shatteredpixel.shatteredpixeldungeon.ui.Button){ if (z.active) out.add( (com.shatteredpixel.shatteredpixeldungeon.ui.Button) o ); if (text != null) buttons( (Group) o, new ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.Button>(), text ); } else if (o instanceof Group) buttons( (Group) o, out, text ); } }
	ArrayList<ScrollPane> panes( Group g, ArrayList<ScrollPane> r ) throws Exception { for (Object o : kids( g )) if (o instanceof ScrollPane) r.add( (ScrollPane) o ); else if (o instanceof Group) panes( (Group) o, r ); return r; }

	// ── 종류 표
	ArrayList<Class> items = new ArrayList<>(), mobs = new ArrayList<>(), buffs = new ArrayList<>();
	void lists() throws Exception {
		if (!items.isEmpty()) return; Set<String> skip = new HashSet<>( Arrays.asList( "Item", "Potion", "Scroll", "Wand", "Weapon", "MeleeWeapon", "Armor", "Ring", "Artifact", "MissileWeapon", "Bag", "Belongings$Backpack", "EquipableItem", "Food", "Key", "Stone", "Runestone", "Trinket", "Bomb", "BrokenSeal", "DevRemote", "DevSummoner", "DevRoute", "BurgerSet", "ModernConsumable", "HurledItem", "Dish", "ItemStatusHandler", "CorpseDust", "EscapeCrystal", "ExoticPotion", "ExoticScroll", "Plant$Seed", "Plant$Seed$PlaceHolder", "CraftedWand", "TengusMask", "KingsCrown", "GuidePage", "AlchemyPage", "RegionLorePage$Sewers", "RegionLorePage$Prison", "RegionLorePage$Caves", "RegionLorePage$City", "RegionLorePage$Halls", "ChipCase$ShotChip", "ContractRing", "SummonVault", "ExplorerToolbag$Parcel", "GamblerDeck$ThrownCard" ) );
		for (Class c : allClasses()){ String n = c.getName().replaceAll( ".*\\.", "" ); if (skip.contains( n ) || n.startsWith( "Dev" ) || n.startsWith( "Tengu$" ) || n.endsWith( "$PlaceHolder" ) || c.getName().contains( "Fuzz" )) continue; Object o; try { java.lang.reflect.Constructor k = c.getDeclaredConstructor(); k.setAccessible( true ); o = k.newInstance(); } catch (Throwable e){ continue; }
			if (o instanceof Item){ String nm; try { nm = ((Item) o).name(); } catch (Throwable e){ bug( "아이템 이름", n, e ); continue; } if (nm == null || broken( nm )){ log( "이름 없는 아이템(건너뜀) " + n ); continue; } items.add( c ); }
			else if (o instanceof Mob){ if (((Mob) o).spriteClass == null){ log( "그림 없는 몹(건너뜀) " + n ); continue; } mobs.add( c ); } else buffs.add( c ); }
		log( "종류 아이템 " + items.size() + " 몹 " + mobs.size() + " 버프 " + buffs.size() );
	}
	//제 층이 있어야만 움직이는 것 (보스·금고·결투장 장치)은 이름·설명·저장만 보고 아무 데나 세우지 않음 — 보스는 boss 일에서 제자리에서 싸움
	boolean placed( Object m ){ String n = sname( m ); if (n.startsWith( "Vault" ) || n.matches( "Ratmogrify\\$TransmogRat|CrystalCore|GnollGeomancer|Pylon|CastleLight|GnollGatekeeper|BossEcho|WaterClone.*|SmokeBomb\\$NinjaLog|Archmage.*|.*(Goo|Tengu|DM300|DwarfKing|YogDzewa|YogFist|RedDragon|VampireLord|GnollWarlord|YogFragment|SanctuaryColossus|DarkShadow).*" )) return true; for (Class c = m.getClass(); c != null; c = c.getSuperclass()) if (c.getSimpleName().equals( "Champion" ) || c.getSimpleName().equals( "YogFist" )) return true; return m instanceof Mob && (((Mob) m).properties().contains( Char.Property.BOSS ) || ((Mob) m).properties().contains( Char.Property.BOSS_MINION )); }
	Mob prep( Mob m ){ if (m instanceof Statue && ((Statue) m).weapon() == null) ((Statue) m).createWeapon( false ); if (m instanceof Mimic && ((Mimic) m).items == null) ((Mimic) m).items = new ArrayList<Item>(); if (m instanceof Mimic) ((Mimic) m).setLevel( Math.max( 1, Dungeon.depth ) ); if (m instanceof Bee) { ((Bee) m).spawn( Math.max( 1, Dungeon.depth ) ); m.HP = m.HT; } if (m.HT <= 0 || m.HP <= 0){ m.HT = Math.max( 20, m.HT ); m.HP = m.HT; } return m; }
	Object make( Class c ) throws Exception { java.lang.reflect.Constructor k = c.getDeclaredConstructor(); k.setAccessible( true ); return k.newInstance(); }
	Item item( Class c ) throws Exception { Item i = (Item) make( c ); if (chance( 50 )) i.random(); if (i.isUpgradable() && chance( 25 )) try { i.upgrade( ri( 11 ) ); } catch (Throwable e){ bug( "강화 " + sname( i ), "", e ); } if (chance( 15 ) && i instanceof EquipableItem) i.cursed = true; if (i instanceof Weapon && chance( 30 )) ((Weapon) i).enchant( i.cursed ? Weapon.Enchantment.randomCurse() : Weapon.Enchantment.random() ); if (i instanceof Armor && chance( 30 )) ((Armor) i).inscribe( i.cursed ? Armor.Glyph.randomCurse() : Armor.Glyph.random() ); if (chance( 55 )) i.identify( false ); if (i.stackable && chance( 40 )) i.quantity( 1 + ri( 5 ) ); return i; }

	// ── 저장 견주기
	String tell( Item i ){ if (i == null) return "없음"; String t; try { t = i.info(); } catch (Throwable e){ t = "설명 오류 " + e; bug( "아이템 설명", sname( i ), e ); } return sname( i ) + " x" + i.quantity() + " +" + i.trueLevel() + (i.cursed ? " 저주" : "") + (i.isIdentified() && !(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.trinkets.Trinket) ? " 감정" : "") + " " + t.replace( '\n', ' ' ); }
	void tell( Item i, String at, TreeMap<String, String> m ){ int k = 0; while (m.containsKey( at + "#" + k )) k++; m.put( at + "#" + k, tell( i ) ); if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag) for (Item q : ((com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag) i).items) tell( q, at + ">" + sname( i ) + ">" + sname( q ), m ); }
	String tell( Buff b ){ String t = ""; try { if (b.icon() != BuffIndicator.NONE) t = b.name() + ": " + b.desc(); } catch (Throwable e){ bug( "버프 설명", sname( b ), e ); } return t.replace( '\n', ' ' ); }
	TreeMap<String, String> state(){
		TreeMap<String, String> m = new TreeMap<>(); Hero h = Dungeon.hero; m.put( "영웅", h.heroClass + " " + h.another + " " + h.subClass + " " + sname( h.armorAbility ) + " HP" + h.HP + "/" + h.HT + " lv" + h.lvl + " exp" + h.exp + " STR" + h.STR + " 금" + Dungeon.gold + " 에너지" + Dungeon.energy + " 층" + Dungeon.depth + "/" + Dungeon.branch + " @" + h.pos + " 방패" + h.shielding() + " 배고픔" + (h.buff( Hunger.class ) == null ? "-" : h.buff( Hunger.class ).hunger()) );
		int t = 0; for (LinkedHashMap<Talent, Integer> tier : h.talents) m.put( "특성" + (++t), tier.toString() );
		for (Buff b : h.buffs()){ if (b instanceof FlavourBuff && b.cooldown() <= 2) continue; String k = "버프 " + sname( b ); int n = 0; while (m.containsKey( k + "#" + n )) n++; m.put( k + "#" + n, tell( b ) ); }
		tell( h.belongings.weapon, "무기", m ); tell( h.belongings.armor, "갑옷", m ); tell( h.belongings.artifact, "유물", m ); tell( h.belongings.misc, "기타", m ); tell( h.belongings.ring, "반지", m ); tell( h.belongings.secondWep, "둘째", m ); for (Item i : h.belongings.backpack.items) tell( i, "가방 " + sname( i ), m );
		for (int i = 0; i < QuickSlot.SIZE; i++) m.put( "퀵슬롯" + i, sname( Dungeon.quickslot.getItem( i ) ) );
		Level l = Dungeon.level; m.put( "층", sname( l ) + " 잠김" + l.locked + " 몹" + l.mobs.size() + " 풀" + l.plants.size + " 덫" + l.traps.size + " 느낌" + l.feeling );
		TreeMap<String, ArrayList<String>> mm = new TreeMap<>(); for (Mob q : l.mobs){ String b = ""; TreeSet<String> bs = new TreeSet<>(); for (Buff f : q.buffs()) bs.add( sname( f ) ); String k = "몹 " + sname( q ), v = "HP" + q.HP + "/" + q.HT + " " + q.alignment + " " + bs; ArrayList<String> r = mm.get( k ); if (r == null) mm.put( k, r = new ArrayList<>() ); r.add( v ); } for (Map.Entry<String, ArrayList<String>> e : mm.entrySet()){ Collections.sort( e.getValue() ); m.put( e.getKey(), e.getValue().toString() ); }
		for (Heap p : l.heaps.valueList()){ StringBuilder b = new StringBuilder( p.type + " " ); for (Item i : p.items) if (!(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.journal.DocumentPage)) b.append( sname( i ) + "x" + i.quantity() + "+" + i.trueLevel() + "," ); if (b.toString().contains( "," )) m.put( "더미@" + p.pos, b.toString() ); }
		for (Map.Entry<Class<? extends Blob>, Blob> b : l.blobs.entrySet()) if (b.getValue() != null && b.getValue().volume > 0) m.put( "기체 " + b.getKey().getSimpleName(), "" + b.getValue().volume );
		return m; }
	TreeMap<String, String> before; String loadHow = "";
	void compare(){ if (before == null) return; TreeMap<String, String> a = before, b = state(); before = null; saves++; TreeSet<String> ks = new TreeSet<>( a.keySet() ); ks.addAll( b.keySet() );
		for (String k : ks){ String x = a.get( k ), y = b.get( k ); if (x == null ? y == null : x.equals( y )) continue; if (x != null && y != null && k.startsWith( "버프" ) && x.replaceAll( "[0-9.]+", "#" ).equals( y.replaceAll( "[0-9.]+", "#" ) )) continue; if (k.startsWith( "몹" ) && x != null && y != null && x.replaceAll( "[0-9.]+", "#" ).equals( y.replaceAll( "[0-9.]+", "#" ) )) continue; if (k.startsWith( "기체" ) || k.contains( "ClassArmor$Charger" ) || k.contains( "SpiritSwitch" ) || k.contains( "Toolbag" ) || k.contains( "TamingCapsule" ) || k.contains( "PlaceHolder" )) continue; int i = 0; if (x != null && y != null) while (i < Math.min( x.length(), y.length() ) && x.charAt( i ) == y.charAt( i )) i++; int f = Math.max( 0, i - 40 );
			bug( "저장 어긋남", loadHow + " " + k.replaceAll( "@-?[0-9]+", "@" ).replaceAll( "#[0-9]+", "" ) + (x == null ? " 새로 생김" : y == null ? " 사라짐" : ""), new Diff( "앞 [" + (x == null ? "" : x.substring( Math.min( f, x.length() ), Math.min( x.length(), i + 120 ) )) + "] 뒤 [" + (y == null ? "" : y.substring( Math.min( f, y.length() ), Math.min( y.length(), i + 120 ) )) + "]" ) ); } }
	static class Diff extends Throwable { Diff( String s ){ super( s, null, false, false ); } @Override public String toString(){ return getMessage(); } }
	//묶음에 넣었다 꺼내 다시 넣은 것이 같은지
	void bundleTest( Bundlable o ){ String n = sname( o ); try { Bundle b = new Bundle(); b.put( "o", o ); String s1 = b.toString(); Bundle r = Bundle.read( new ByteArrayInputStream( s1.getBytes( "UTF-8" ) ) ); Bundlable q = r.get( "o" ); if (q == null){ bug( "묶음", n + " 되살아나지 않음", null ); return; } if (q.getClass() != o.getClass()) bug( "묶음", n + " → " + sname( q ), null ); Bundle b2 = new Bundle(); b2.put( "o", q ); String s2 = b2.toString(); if (!sort( s1 ).equals( sort( s2 ) )){ int i = 0; String x = sort( s1 ), y = sort( s2 ); while (i < Math.min( x.length(), y.length() ) && x.charAt( i ) == y.charAt( i )) i++; bug( "묶음 어긋남", n, new Diff( "앞 " + x.substring( Math.max( 0, i - 60 ), Math.min( x.length(), i + 100 ) ) + " 뒤 " + y.substring( Math.max( 0, i - 60 ), Math.min( y.length(), i + 100 ) ) ) ); } if (o instanceof Item){ String a = tell( (Item) o ), c = tell( (Item) q ); if (!a.equals( c )){ int i = 0; while (i < Math.min( a.length(), c.length() ) && a.charAt( i ) == c.charAt( i )) i++; bug( "묶음 설명 어긋남", n, new Diff( "앞 " + a.substring( Math.max( 0, i - 40 ), Math.min( a.length(), i + 90 ) ) + " 뒤 " + c.substring( Math.max( 0, i - 40 ), Math.min( c.length(), i + 90 ) ) ) ); } } } catch (Throwable e){ bug( "묶음 오류 " + n, "", e ); } }
	static String sort( String s ){ String[] p = s.replaceAll( "\"id\":-?[0-9]+", "" ).replaceAll( "\"(seen|cursedKnown|levelKnown)\":(true|false)", "" ).replaceAll( "[{}\\[\\]]", "," ).split( "," ); Arrays.sort( p ); return String.join( ",", p ); }

	// ── 늘 맞아야 하는 것
	int invAt = 0; HashMap<Mob, Integer> deadSeen = new HashMap<>();
	void invariants( Hero h ){
		Level l = Dungeon.level; if (h.HT <= 0) bug( "규칙", "최대 체력 0 이하 " + h.HT, null ); if (h.HP > h.HT) bug( "규칙", "체력이 최대를 넘음 " + sname( l ), null ); if (h.pos < 0 || h.pos >= l.length()) bug( "규칙", "영웅이 층 밖 " + h.pos, null ); else if (l.solid[h.pos] && !l.passable[h.pos] && l.map[h.pos] != com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.OPEN_DOOR) bug( "규칙", "영웅이 벽 속 " + sname( l ) + " 지형 " + l.map[h.pos], null );
		HashMap<Integer, Char> at = new HashMap<>(); at.put( h.pos, h ); HashMap<Mob, Integer> dead = new HashMap<>();
		for (Mob m : l.mobs.toArray( new Mob[0] )){ if (m.pos < 0 || m.pos >= l.length()){ if (m.isAlive()) bug( "규칙", "몹이 층 밖 " + sname( m ), null ); continue; } Char o = at.put( m.pos, m ); if (o != null && m.isAlive() && o.isAlive()) bug( "규칙", "한 칸에 둘 " + sname( o ) + " + " + sname( m ), null ); if (m.sprite == null) bug( "규칙", "그림 없는 몹 " + sname( m ), null ); else if (m.sprite.parent == null && m.isAlive()) bug( "규칙", "화면에 없는 몹 " + sname( m ), null ); if (!m.isAlive()){ int n = deadSeen.containsKey( m ) ? deadSeen.get( m ) + 1 : 1; dead.put( m, n ); if (n == 4) bug( "규칙", "죽었는데 남은 몹 " + sname( m ), null ); } if (m.HP > m.HT) bug( "규칙", "몹 체력이 최대를 넘음 " + sname( m ), new Diff( m.HP + "/" + m.HT ) ); }
		deadSeen = dead; IdentityHashMap<Item, Boolean> once = new IdentityHashMap<>(); for (Item i : h.belongings.backpack.items){ if (i == null){ bug( "규칙", "가방에 빈 물건", null ); continue; } if (i.quantity() <= 0) bug( "규칙", "수량 0 이하 " + sname( i ) + " " + i.quantity(), null ); if (once.put( i, true ) != null) bug( "규칙", "가방에 같은 물건이 두 번 " + sname( i ), null ); if (i == h.belongings.weapon || i == h.belongings.armor || i == h.belongings.ring || i == h.belongings.artifact || i == h.belongings.misc) { String bl = ""; for (Item q : h.belongings.backpack.items) bl += " " + sname( q ) + "." + Integer.toHexString( System.identityHashCode( q ) ); bug( "규칙", "찬 물건이 가방에도 있음 " + sname( i ), new Diff( "가방" + bl + " / 무기 " + sname( h.belongings.weapon ) + " 갑옷 " + sname( h.belongings.armor ) + " 둘째 " + sname( h.belongings.secondWep ) ) ); } }
		if (h.belongings.backpack.items.size() > 60) for (Item i : new ArrayList<>( h.belongings.backpack.items.subList( 40, h.belongings.backpack.items.size() ) )) if (!i.unique) i.detachAll( h.belongings.backpack );
	}

	// ── 한 판의 흐름
	Object gs; long gsAt; boolean busyNoted; int st = 0; long next, ready0 = System.currentTimeMillis(), wnd0, sessEnd, travelAt, saveAt, sceneAt; int wndHits; Window lastWnd; boolean mortal, moving; String lastScene = "";
	int heroNo(){ if (mode.matches( "play|mix|pick|stack" ) || mode.equals( "mortal" ) && who > 0) return who % 16; return (part + turn * 5) % 16; }
	int turn = 0; static final File CNT = new File( "ap/save/count.txt" ); int count() throws Exception { int n = 0; if (CNT.exists()){ BufferedReader r = new BufferedReader( new FileReader( CNT ) ); n = Integer.parseInt( r.readLine().trim() ); r.close(); } FileWriter w = new FileWriter( CNT ); w.write( "" + (n + 1) ); w.close(); return n; }
	@Override void tick() throws Exception {
		try { fuzz(); } catch (Throwable e){ while (e instanceof java.lang.reflect.InvocationTargetException && e.getCause() != null) e = e.getCause(); bug( "누름 오류", "", e ); next = System.currentTimeMillis() + 200; }
	}
	void newGame() throws Exception {
		sessions++; turn = count(); Object[] w = WHO[heroNo()]; HeroClass c = (HeroClass) w[0]; openHero( c ); GamesInProgress.curSlot = 1 + ri( 3 ); GamesInProgress.selectedClass = c; AnotherMode.selected = (Boolean) w[1] || AnotherMode.guest( AnotherMode.base( c ) ) == c && AnotherMode.base( c ) != c;
		int ch = 0; if (chance( 30 )) ch |= Challenges.INVERTED_DUNGEON; if (chance( 40 )) ch |= Challenges.STRONGER_BOSSES; if (chance( 30 )) ch |= Challenges.CHAMPION_ENEMIES; if (chance( 12 )) ch |= Challenges.DARKNESS; if (chance( 12 )) ch |= Challenges.SWARM_INTELLIGENCE; if (chance( 8 )) ch |= 1 << ri( 7 ); SPDSettings.challenges( ch ); SPDSettings.experiment( false );
		Dungeon.hero = null; Dungeon.daily = false; Dungeon.initSeed(); ActionIndicator.clearAction(); InterlevelScene.mode = InterlevelScene.Mode.DESCEND; mortal = mode.equals( "mortal" ); note( "새 게임 " + c + " " + w[1] + " 도전 " + ch ); log( "판 " + sessions + " " + c + (AnotherMode.selected ? " 어나더" : "") + " 도전 " + ch );
		st = 1; moving = true; ready0 = System.currentTimeMillis(); Game.switchScene( InterlevelScene.class ); }
	void go( int d, int b ) throws Exception { note( "이동 " + d + "/" + b ); did( "이동" ); closeAll(); if (asking()) GameScene.cancelCellSelector(); Dungeon.level.locked = false; for (Buff q : Dungeon.hero.buffs()) if (q instanceof LockedFloor) q.detach(); Level.beforeTransition(); InterlevelScene.mode = InterlevelScene.Mode.RETURN; InterlevelScene.returnDepth = d; InterlevelScene.returnBranch = b; InterlevelScene.returnPos = -1; moving = true; Game.switchScene( InterlevelScene.class ); }
	void did( String k ){ Integer n = did.get( k ); did.put( k, n == null ? 1 : n + 1 ); }

	boolean extra( Hero h ) throws Exception { return false; }   //Mix가 덮어씀
	void fuzz() throws Exception {
		long now = System.currentTimeMillis(); if (Game.scene() == null) return; Game.timeScale = 6f; size( now );
		String sc = sname( Game.scene() ); if (!sc.equals( lastScene )){ lastScene = sc; sceneAt = now; }
		if (st == 0){ if (Gdx.graphics.getWidth() > 1300 || !wide && Gdx.graphics.getWidth() != 405) return; if (!(Game.scene() instanceof WelcomeScene || Game.scene() instanceof TitleScene)) return; Badges.loadGlobal(); lists(); if (mode.equals( "gen" )){ st = 50; return; } if (cold()) return; newGame(); return; }
		if (st == 50){ for (int i = 0; i < 4; i++) gen(); if (now > endMs) fin( "시간" ); return; }
		if (Game.scene() instanceof InterlevelScene){ Object b = get( Game.scene(), InterlevelScene.class, "btnContinue" ); if (b != null && ((StyledButton) b).active) press( b ); Object er = get( Game.scene(), InterlevelScene.class, "error" ); if (er != null){ bug( "층 만들기 " + Dungeon.depth + "/" + Dungeon.branch, "", (Throwable) er ); st = 9; newGame(); return; } if (now - sceneAt > 45000){ bug( "층 이동이 끝나지 않음", InterlevelScene.mode + " " + Dungeon.depth + "/" + Dungeon.branch, null ); set( null, InterlevelScene.class, "thread", null ); newGame(); } return; }
		if (resume){ if (!(Game.scene() instanceof TitleScene) || now - sceneAt < 300) return; resume = false; Dungeon.hero = null; ActionIndicator.clearAction(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); return; }
		if (Game.scene() instanceof AlchemyScene){ alchemy( now ); return; }
		if (!(Game.scene() instanceof GameScene)){ if (now - sceneAt > 2500){ did( "장면 " + sc ); Window w = anyWindow(); if (w != null) w.hide(); if (now > endMs) fin( "시간" ); newGame(); } return; }
		Hero h = Dungeon.hero; if (h == null || Dungeon.level == null || h.sprite == null) return; if (Game.scene() != gs){ gs = Game.scene(); gsAt = now; } if (now - gsAt < 250) return;
		if (now < next) return;
		if (!h.isAlive()){ dead( now ); return; }
		if (moving && h.ready){ moving = false; ready0 = now; compare(); arriveAt( h ); return; }
		Window w = top(); if (w != null){ ready0 = now; window( w, now ); return; }
		if (GameScene.lastUnstuck != null){ bug( "멈춤 풀림", GameScene.lastUnstuck.replaceAll( "-?[0-9.]+$", "" ) + " 층 " + sname( Dungeon.level ), null ); GameScene.lastUnstuck = null; }
		wndHits = 0; lastWnd = null;
		if (asking()){ if (h.ready) answer( h ); else if (now - ready0 > 9000) GameScene.cancelCellSelector(); return; }
		if (!h.ready || h.curAction != null && now - ready0 < 6000){ if (chance( 2 )){ if (!busyNoted) note( "바쁜 중에 칸 누름" ); busyNoted = true; tapWorld( Math.max( 0, Math.min( Dungeon.level.length() - 1, h.pos + ri( 7 ) - 3 + (ri( 7 ) - 3) * Dungeon.level.width() ) ) ); } if (now - ready0 > 25000) stuckNow( h, now ); return; }
		if (h.curAction != null){ h.curAction = null; return; }
		busyNoted = false; ready0 = now; acts++; if (!mortal && h.HP < h.HT * 0.6f) h.HP = h.HT; if (h.buff( Hunger.class ) != null && !mortal) h.buff( Hunger.class ).satisfy( 60 ); if (++invAt % 6 == 0) invariants( h );
		if (now > endMs){ coldSave( h ); return; }
		if (now > sessEnd){ newGame(); return; }
		if (now > saveAt){ saveAt = now + 14000 + ri( 16000 ); if (Dungeon.level != null){ save( "이어 하기" ); return; } }
		if (extra( h )) ; else if (mode.equals( "items" )) itemStep( h ); else if (mode.equals( "mobs" )) mobStep( h ); else if (mode.equals( "buffs" )) buffStep( h ); else { if (now > travelAt){ travel( h, now ); return; } act( h ); }
	}
	void save( String how ) throws Exception { note( "저장하고 이어 하기" ); did( "저장" ); Dungeon.saveAll(); before = state(); loadHow = how; moving = true; resume = true; Game.switchScene( TitleScene.class ); } boolean resume = false;
	//아예 껐다 켜기: 끝날 때 저장해 두고 다음 실행이 이어 받아 견줌
	void coldSave( Hero h ) throws Exception { note( "껐다 켜기 저장" ); Dungeon.saveAll(); ObjectOutputStream o = new ObjectOutputStream( new FileOutputStream( "ap/save/cold.bin" ) ); o.writeInt( GamesInProgress.curSlot ); o.writeObject( state() ); o.close(); fin( "시간" ); }
	@SuppressWarnings("unchecked") boolean cold() throws Exception { File f = new File( "ap/save/cold.bin" ); if (!f.exists()) return false; ObjectInputStream i = new ObjectInputStream( new FileInputStream( f ) ); GamesInProgress.curSlot = i.readInt(); before = (TreeMap<String, String>) i.readObject(); i.close(); f.delete(); loadHow = "껐다 켜기"; note( "껐다 켜고 이어 하기" ); st = 2; moving = true; sessions++; sessEnd = System.currentTimeMillis() + 25000; travelAt = sessEnd; saveAt = sessEnd; Dungeon.hero = null; ActionIndicator.clearAction(); InterlevelScene.mode = InterlevelScene.Mode.CONTINUE; Game.switchScene( InterlevelScene.class ); return true; }
	void stuckNow( Hero h, long now ) throws Exception {
		StringBuilder ac = new StringBuilder(); for (Actor q : Actor.all().toArray( new Actor[0] )) if (!(q instanceof Buff)) ac.append( " " + sname( q ) + ":" + q.cooldown() ); String th = ""; for (Map.Entry<Thread, StackTraceElement[]> e : Thread.getAllStackTraces().entrySet()) if (e.getKey().getName().contains( "Actor" )){ int n = 0; for (StackTraceElement s : e.getValue()) if (n++ < 14) th += "\n      " + s; }
		Field cf = Actor.class.getDeclaredField( "current" ); cf.setAccessible( true ); Object cu = cf.get( null ); bug( "멈춤(25초)", "차례 " + sname( cu ) + " 층 " + sname( Dungeon.level ) + " 영웅 동작 " + sname( h.curAction ), new Diff( "지금 " + Actor.now() + " 차례들" + ac + th ) ); ready0 = now; newGame(); }
	void dead( long now ) throws Exception { if (deadAt == 0){ deadAt = now; did( "죽음" ); note( "죽음" ); } Window w = top(); if (w != null && now - deadAt > 1200){ window( w, now ); if (Dungeon.hero != null && Dungeon.hero.isAlive()) deadAt = 0; } if (now - deadAt > 7000){ deadAt = 0; if (now > endMs) fin( "시간" ); newGame(); } } long deadAt;

	// ── 준비
	void arriveAt( Hero h ) throws Exception {
		long now = System.currentTimeMillis(); next = now + 120; if (st == 1){ st = 2; setup( h ); travelAt = now + 1500; saveAt = now + 20000 + ri( 15000 ); sessEnd = now + (mode.matches( "items|mobs|buffs|pick" ) ? 240000 : mode.matches( "brew|stack" ) ? 9000000 : mortal ? 100000 : 170000); if (mode.equals( "mix" )){ int[] D = { 3, 4, 8, 13, 18, 23, 27 }; go( D[ri( InvertedDungeon.on() ? 6 : 7 )], 0 ); } else if (mode.matches( "items|mobs|buffs|pick|brew|stack" )) go( 3 + ri( 2 ), 0 ); return; }
		if (mode.matches( "play|levels|mortal" )) Arrays.fill( Dungeon.level.mapped, true ); }
	void setup( Hero h ) throws Exception {
		int[] LV = { 1, 6, 12, 14, 20, 24, 30, 30 }; int L = mode.matches( "boss|items|mobs|buffs|pick|brew|stack" ) || mode.equals( "mix" ) && chance( 70 ) ? 30 : LV[ri( LV.length )]; while (h.lvl < L) h.earnExp( h.maxExp(), Fuzz.class ); h.STR = 25; Dungeon.gold = 20000; Dungeon.energy = 200; closeAll();
		HeroSubClass[] subs = h.heroClass.subClasses(); if (L >= 12 && subs.length > 0){ TengusMask m = new TengusMask(); m.collect(); m.execute( h, "WEAR" ); closeAll(); HeroSubClass s = subs[(turn + part) % subs.length]; note( "전직 " + s ); did( "전직 " + s ); m.choose( s ); }
		if (h.belongings.armor == null){ Armor a = new PlateArmor(); a.identify(); h.belongings.armor = a; a.activate( h ); }
		if (L >= 20){ ArmorAbility[] ab = h.heroClass.armorAbilities(); KingsCrown k = new KingsCrown(); k.collect(); set( null, Item.class, "curUser", h ); ArmorAbility a = chance( 8 ) ? new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.Ratmogrify() : ab[(turn + part + (turn + part) / Math.max( 1, subs.length )) % ab.length]; note( "갑옷 능력 " + sname( a ) ); did( "갑옷 " + sname( a ) ); k.upgradeArmor( h, h.belongings.armor, a ); }
		for (int t = 1; t <= 4; t++) for (int g = 0; g < 40 && h.talentPointsAvailable( t ) > 0; g++){ ArrayList<Talent> can = new ArrayList<>(); for (Map.Entry<Talent, Integer> e : h.talents.get( t - 1 ).entrySet()) if (e.getValue() < e.getKey().maxPoints()) can.add( e.getKey() ); if (can.isEmpty()) break; h.upgradeTalent( any( can ) ); }
		for (int i = 0; i < 14; i++) give( h, any( items ) ); h.updateHT( true ); h.HP = h.HT; }
	void give( Hero h, Class c ) throws Exception { try { Item i = item( c ); note( "얻음 " + sname( i ) + " +" + i.level() + " x" + i.quantity() ); if (!i.collect()) return; } catch (Throwable e){ bug( "아이템 만들기 " + c.getSimpleName(), "", e ); } }

	// ── 층 옮기기
	static final int[][] BR = { { 3, 9 }, { 8, 9 }, { 13, 7 }, { 13, 8 }, { 12, 1 }, { 13, 1 }, { 14, 1 }, { 17, 1 }, { 18, 1 }, { 1, 10 }, { 1, 11 } };
	void travel( Hero h, long now ) throws Exception {
		travelAt = now + (mode.equals( "boss" ) ? 75000 : 38000) + ri( 15000 ); if (chance( 60 )) Routes.caves = Routes.Caves.values()[ri( Routes.Caves.values().length )]; if (chance( 60 )) Routes.halls = Routes.Halls.values()[ri( Routes.Halls.values().length )];
		int d, b = 0; if (mode.equals( "boss" ) || chance( 25 )){ int[] B = { 5, 10, 15, 15, 20, 25, 25, 30 }; d = B[mode.equals( "boss" ) ? (part + bossNo++) % B.length : ri( B.length )]; if (InvertedDungeon.on() && d == 30) d = 25; if (chance( 9 )){ d = 13; b = 8; } else if (InvertedDungeon.on() && chance( 25 )){ d = 1; b = 11; } } else if (chance( 25 )){ int[] q = BR[ri( BR.length )]; d = q[0]; b = q[1]; if (b >= 10 && !InvertedDungeon.on()) b = 9; } else d = 1 + ri( InvertedDungeon.on() ? 25 : 30 );
		if (chance( 50 ) || d % 5 == 0 || b >= 7) Dungeon.generatedLevels.remove( (Integer) (d + 1000 * b) ); go( d, b ); } int bossNo = 0;

	// ── 층만 거듭 만들어 봄 (화면 없이): 몹이 겹치거나 벽에 낀 것, 물건이 벽 속에 있는 것, 출구까지 길이 없는 것, 저장했다 꺼내면 달라지는 것
	int gn = 0; static final int[] OPEN = { com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.DOOR, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.OPEN_DOOR, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.LOCKED_DOOR, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.HERO_LKD_DR, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.CRYSTAL_DOOR, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.SECRET_DOOR, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.LOCKED_EXIT, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.UNLOCKED_EXIT, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.BARRICADE, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.MINE_BOULDER, com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.MINE_CRYSTAL };
	void gen() throws Exception {
		if (gn++ % 60 == 0){ sessions++; Object[] w = WHO[ri( 16 )]; HeroClass c = (HeroClass) w[0]; GamesInProgress.curSlot = 1; GamesInProgress.selectedClass = c; AnotherMode.selected = (Boolean) w[1] || AnotherMode.guest( AnotherMode.base( c ) ) == c && AnotherMode.base( c ) != c; int ch = 0; for (int i = 0; i < 14; i++) if (chance( 15 )) ch |= 1 << i; if (chance( 40 )) ch |= Challenges.INVERTED_DUNGEON; else ch &= ~Challenges.INVERTED_DUNGEON; SPDSettings.challenges( ch ); Dungeon.hero = null; Dungeon.initSeed(); Dungeon.init(); }
		if (chance( 40 )) Routes.caves = Routes.Caves.values()[ri( Routes.Caves.values().length )]; if (chance( 40 )) Routes.halls = Routes.Halls.values()[ri( Routes.Halls.values().length )]; try { set( null, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Blacksmith.Quest.class, "type", 1 + ri( 2 ) ); } catch (Throwable e){ }
		int d, b = 0; if (chance( 22 )){ int[] q = BR[ri( BR.length )]; d = q[0]; b = q[1]; if (b >= 10 && !InvertedDungeon.on()) b = 9; } else d = 1 + ri( InvertedDungeon.on() ? 25 : 30 ); Dungeon.depth = d; Dungeon.branch = b; acts++; Level l; String n = d + "/" + b;
		try { l = Dungeon.newLevel(); } catch (Throwable e){ bug( "층 만들기 " + (InvertedDungeon.on() ? "뒤집힌 " : ""), "", e ); note( "층 " + n ); return; }
		Dungeon.level = l; n = (InvertedDungeon.on() ? "뒤집힌 " : "") + sname( l ) + (b == 1 ? "" : ""); did( "층 " + n ); note( "층 " + d + "/" + b + " " + n + " 갈림 " + Routes.caves + "/" + Routes.halls ); HashMap<Integer, Mob> at = new HashMap<>();
		for (Mob m : l.mobs){ if (m.pos < 0 || m.pos >= l.length()){ bug( "층 규칙", n + " 층 밖 몹 " + sname( m ), null ); continue; } Mob o = at.put( m.pos, m ); if (o != null) bug( "층 규칙", n + " 한 칸에 둘 " + sname( o ) + " + " + sname( m ), null ); if (l.solid[m.pos] && !l.passable[m.pos] && !(m instanceof NPC) && !m.properties().contains( Char.Property.IMMOVABLE ) && l.map[m.pos] != com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.DOOR) bug( "층 규칙", n + " 벽에 낀 몹 " + sname( m ) + " 지형 " + l.map[m.pos], null ); if (m.HP <= 0 || m.HT <= 0) bug( "층 규칙", n + " 체력 없는 몹 " + sname( m ), null ); if (m.properties().contains( Char.Property.LARGE ) && !l.openSpace[m.pos]) bug( "층 규칙", n + " 좁은 데 선 큰 몹 " + sname( m ), null ); }
		for (Heap h : l.heaps.valueList()){ if (h.items == null || h.items.isEmpty()) bug( "층 규칙", n + " 빈 더미 " + h.type, null ); if (l.solid[h.pos] && !l.passable[h.pos]) bug( "층 규칙", n + " 벽 속 물건 " + h.type + " " + (h.peek() == null ? "" : sname( h.peek() )) + " 지형 " + l.map[h.pos], null ); for (Item i : h.items) if (i == null) bug( "층 규칙", n + " 더미에 빈 물건", null ); else if (i.quantity() <= 0) bug( "층 규칙", n + " 수량 0 " + sname( i ), null ); }
		LevelTransition in = l.getTransition( null ); if (in == null){ if (!Dungeon.bossLevel() && b == 0) bug( "층 규칙", n + " 들어오는 자리가 없음", null ); return; }
		boolean[] ok = new boolean[l.length()]; for (int i = 0; i < ok.length; i++){ ok[i] = l.passable[i] || l.avoid[i] && !l.solid[i] || l.pit[i]; for (int t : OPEN) if (l.map[i] == t) ok[i] = true; if (b == 1 && l.map[i] == com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.WALL && l.insideMap( i )) ok[i] = true; }
		PathFinder.setMapSize( l.width(), l.height() ); PathFinder.buildDistanceMap( in.cell(), ok ); for (LevelTransition t : l.transitions){ boolean near = false; for (int c = 0; c < l.length(); c++) if (t.inside( c ) && PathFinder.distance[c] != Integer.MAX_VALUE) near = true; if (!near && !(l instanceof PrisonBossLevel)) bug( "층 규칙", n + " 길이 닿지 않는 출입구 " + t.type, null ); }
		if (!Dungeon.bossLevel() && b != 1) for (Heap h : l.heaps.valueList()) if (PathFinder.distance[h.pos] == Integer.MAX_VALUE && !(l instanceof RegularLevel && ((RegularLevel) l).room( h.pos ) != null && Arrays.asList( "MagicalFireRoom", "SecretRunestoneRoom", "SanctuaryArenaRoom" ).contains( ((RegularLevel) l).room( h.pos ).getClass().getSimpleName() ))) bug( "층 규칙", n + " 닿지 않는 물건 " + h.type + " 지형 " + l.map[h.pos] + " 방 " + (l instanceof RegularLevel ? sname( ((RegularLevel) l).room( h.pos ) ) : "-") + " " + sname( h.peek() ), null );
		if (chance( 25 )) try { Bundle q = new Bundle(); q.put( "l", l ); int bytes = q.toString().length(); Bundle z = Bundle.read( new ByteArrayInputStream( q.toString().getBytes( "UTF-8" ) ) ); Actor.clear(); Dungeon.level = null; Level k = (Level) z.get( "l" ); if (k == null) bug( "층 저장", n + " 되살아나지 않음", null ); else { if (k.mobs.size() != l.mobs.size()) bug( "층 저장", n + " 몹 수 달라짐", new Diff( l.mobs.size() + " → " + k.mobs.size() ) ); if (k.heaps.size < l.heaps.size - 2) bug( "층 저장", n + " 더미 수 달라짐", new Diff( l.heaps.size + " → " + k.heaps.size ) ); if (k.traps.size != l.traps.size || k.plants.size != l.plants.size || k.transitions.size() != l.transitions.size() || k.customTiles.size() != l.customTiles.size()) bug( "층 저장", n + " 덫·풀·출입구·덧그림 달라짐", null ); if (!Arrays.equals( k.map, l.map )) bug( "층 저장", n + " 지형 달라짐", null ); } } catch (Throwable e){ bug( "층 저장 " + n, "", e ); } }

	// ── 창 다루기
	String wndName( Window w ){ return sname( w ); } String n0( Window w ){ return sname( w ); }
	void window( Window w, long now ) throws Exception {
		if (w != lastWnd){ lastWnd = w; wndHits = 0; wnd0 = now; next = now + 60; StringBuilder t = new StringBuilder(); ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.Button> bs = new ArrayList<>(); buttons( w, bs, t ); did( "창 " + wndName( w ) ); note( "창 " + wndName( w ) + " [" + (t.length() > 60 ? t.substring( 0, 60 ) : t).toString().replace( '\n', ' ' ) + "]" ); for (String s : t.toString().split( " ¶ " )) if (broken( s )) bug( "문구", "창 " + wndName( w ) + " " + s, new Diff( t.toString().replace( '\n', ' ' ) ) ); if (!sname( w ).matches( "(Toolbar|AlchemyScene).*|WndTextInput" ) && !(w instanceof com.shatteredpixel.shatteredpixeldungeon.ui.RadialMenu) && !(w instanceof com.shatteredpixel.shatteredpixeldungeon.windows.WndTextInput) && w.camera != null && (w.camera.screenWidth() > Game.width + 7 * PixelScene.defaultZoom || w.camera.screenHeight() > Game.height + 2)) bug( "창 넘침", wndName( w ) + " " + Math.round( w.camera.width ) + "x" + Math.round( w.camera.height ) + " 화면 " + PixelScene.uiCamera.width + "x" + PixelScene.uiCamera.height, null ); else if (w.camera != null && w.camera.zoom < PixelScene.defaultZoom) did( "작게 맞춘 창 " + wndName( w ) + (wide ? " 가로" : " 세로") + " " + w.camera.zoom + "/" + PixelScene.defaultZoom ); if (false) bug( "", "", null ); return; }
		wndHits++; next = now + 40; String n = wndName( w );
		if (n.matches( "WndSettings|WndGame|WndTextInput.*|ItemJournalButton.*|WndChallenges|WndJournal.*|WndKeyBindings|WndLangs|WndSupportPrompt" ) || wndHits > 14 || now - wnd0 > 7000){ note( "창 닫기 " + n ); if (wndHits > 40 || now - wnd0 > 12000 || w instanceof com.shatteredpixel.shatteredpixeldungeon.windows.WndTextInput){ w.hide(); return; } w.onBackPressed(); next = now + 250; return; }
		ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.Button> bs = new ArrayList<>(); buttons( w, bs, null ); int c = ri( 100 );
		if (c < 12 || bs.isEmpty() && c < 60){ note( "뒤로 " + n ); w.onBackPressed(); return; }
		ArrayList<ScrollPane> ps = panes( w, new ArrayList<ScrollPane>() ); if (!ps.isEmpty() && c < 30){ ScrollPane p = any( ps ); note( "스크롤 칸 누름 " + n ); p.onClick( ri( (int) Math.max( 1, p.content().width() ) ), ri( (int) Math.max( 1, p.content().height() ) ) ); return; }
		if (bs.isEmpty()) return; com.shatteredpixel.shatteredpixeldungeon.ui.Button b = any( bs ); note( "단추 " + n + " > " + label( b ) ); if (chance( 45 )) tapUi( b ); else press( b ); }
	String label( Group b ){ try { StringBuilder t = new StringBuilder(); for (Object o : kids( b )) if (o instanceof RenderedTextBlock) t.append( ((RenderedTextBlock) o).text() ); String s = t.toString().replace( '\n', ' ' ); if (s.isEmpty()){ Class<?> c = b.getClass(); while (c.getSimpleName().isEmpty()) c = c.getSuperclass(); s = c.getSimpleName(); if (b instanceof ItemSlot) try { s += " " + sname( get( b, ItemSlot.class, "item" ) ); } catch (Throwable e){ } } return s.length() > 40 ? s.substring( 0, 40 ) : s; } catch (Exception e){ return "?"; } }
	void alchemy( long now ) throws Exception { if (now < next) return; next = now + 90; Window w = anyWindow(); if (w != null){ window( w, now ); return; } if (now - sceneAt > 9000 || chance( 4 )){ note( "솥에서 나감" ); did( "솥" ); if (now - sceneAt > 14000) ShatteredPixelDungeon.switchNoFade( GameScene.class ); else { Method m = Scene().getDeclaredMethod( "onBackPressed" ); m.setAccessible( true ); m.invoke( Game.scene() ); } next = now + 700; return; } ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.Button> bs = new ArrayList<>(); buttons( Game.scene(), bs, null ); if (bs.isEmpty()) return; com.shatteredpixel.shatteredpixeldungeon.ui.Button b = any( bs ); String l = label( b ); note( "솥 단추 " + l ); if (l.contains( "ExitButton" )) return; press( b ); }
	Class<?> Scene(){ return AlchemyScene.class; }

	// ── 칸 고르기
	ArrayList<Mob> seen( Hero h ){ ArrayList<Mob> r = new ArrayList<>(); for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m.pos >= 0 && m.pos < Dungeon.level.length() && Dungeon.level.heroFOV[m.pos] && m.isAlive()) r.add( m ); return r; }
	int near( Hero h, int r ){ Level l = Dungeon.level; int w = l.width(), x = h.pos % w + ri( 2*r + 1 ) - r, y = h.pos / w + ri( 2*r + 1 ) - r; return Math.max( 0, Math.min( w - 1, x ) ) + Math.max( 0, Math.min( l.height() - 1, y ) ) * w; }
	void answer( Hero h ) throws Exception { next = System.currentTimeMillis() + 30; ArrayList<Mob> v = seen( h ); int c = ri( 100 ), cell = -1; if (c < 58 && !v.isEmpty()) cell = any( v ).pos; else if (c < 78) cell = near( h, 1 ); else if (c < 95) cell = near( h, 6 ); else if (c < 97) cell = h.pos; note( "칸 고름 " + cell + (cell >= 0 && Actor.findChar( cell ) != null ? " " + sname( Actor.findChar( cell ) ) : "") ); did( "칸 고름" ); if (cell < 0) GameScene.cancelCellSelector(); else { GameScene.handleCell( cell ); if (asking() && chance( 30 )) GameScene.cancelCellSelector(); } }

	// ── 동작
	void useItem( Hero h, Item i ) throws Exception { ArrayList<String> as = i.actions( h ); if (as.isEmpty()) return; String a = any( as ); if (a.equals( "DROP" ) && chance( 70 )) a = any( as ); for (String q : as) if (broken( i.actionName( q, h ) )) bug( "문구", "동작 이름 " + sname( i ) + " " + q, null ); note( "아이템 " + sname( i ) + " +" + i.level() + " " + a ); did( "아이템 동작" ); if (a.equals( "THROW" ) && chance( 60 ) && !seen( h ).isEmpty()){ Mob m = any( seen( h ) ); if (m == null) return; set( null, Item.class, "curUser", h ); set( null, Item.class, "curItem", i ); i.cast( h, m.pos ); return; } i.execute( h, a ); }
	ArrayList<Item> bag( Hero h ){ ArrayList<Item> r = new ArrayList<>(); for (Item i : h.belongings) if (i != null && (!h.belongings.lostInventory() || i.keptThroughLostInventory())) r.add( i ); return r; }
	void hitSomething( Hero h ) throws Exception { ArrayList<Mob> v = seen( h ); if (v.isEmpty()) return; Mob m = any( v ); for (Mob q : v) if (Dungeon.level.adjacent( q.pos, h.pos ) && chance( 70 )) m = q; note( "누름 " + sname( m ) + "@" + m.pos ); did( "공격·말 걸기" ); GameScene.handleCell( m.pos ); }
	void spawn( Hero h, int n ) throws Exception { Level l = Dungeon.level; PathFinder.buildDistanceMap( h.pos, l.passable, 6 ); ArrayList<Integer> c = new ArrayList<>(); for (int i = 0; i < l.length(); i++) if (PathFinder.distance[i] > 1 && PathFinder.distance[i] <= 6 && Actor.findChar( i ) == null && !l.avoid[i] && l.getTransition( i ) == null && !l.solid[i]) c.add( i ); for (int i = 0; i < n && !c.isEmpty(); i++) mob( any( mobs ), c.remove( ri( c.size() ) ) ); }
	Mob mob( Class c, int cell ) throws Exception { Mob m; try { m = prep( (Mob) make( c ) ); } catch (Throwable e){ return null; } if (placed( m )) return null; if (m instanceof NPC && chance( 80 ) || Dungeon.level.mobs.size() > 40) return null; if (cell == Dungeon.hero.pos) return null; if (m.properties().contains( Char.Property.LARGE ) && !Dungeon.level.openSpace[cell]) return null; m.pos = cell; if (chance( 70 ) && !(m instanceof NPC)) m.state = m.HUNTING; note( "나타남 " + sname( m ) + "@" + cell ); GameScene.add( m ); if (chance( 12 )) Buff.affect( m, (Class) any( Arrays.asList( new Class[]{ ChampionEnemy.Blazing.class, ChampionEnemy.Projecting.class, ChampionEnemy.AntiMagic.class, ChampionEnemy.Giant.class, ChampionEnemy.Blessed.class, ChampionEnemy.Growing.class, GoldenEnemy.class } ) ) ); return m; }
	static final Class[] BAD = { Burning.class, Poison.class, Bleeding.class, Paralysis.class, Blindness.class, Cripple.class, Weakness.class, Vulnerable.class, Hex.class, Slow.class, Chill.class, Frost.class, Roots.class, Terror.class, Dread.class, Charm.class, Amok.class, Vertigo.class, Ooze.class, Corrosion.class, Corruption.class, Doom.class, MagicalSleep.class, Drowsy.class, Haste.class, Adrenaline.class, Levitation.class, Invisibility.class, Bless.class, Barkskin.class, MindVision.class, Light.class, Foresight.class, Healing.class };
	void curse( Char c ) throws Exception { Class q = BAD[ri( BAD.length )]; note( "버프 " + q.getSimpleName() + " → " + sname( c ) ); if (c == Dungeon.hero && (q == Corruption.class || q == Doom.class)) return; Buff b = Buff.affect( c, q ); try { if (b instanceof FlavourBuff) Buff.prolong( c, q, 1 + ri( 8 ) ); else if (b instanceof Burning) ((Burning) b).reignite( c ); else if (b instanceof Poison) ((Poison) b).set( 5 ); else if (b instanceof Bleeding) ((Bleeding) b).set( 4 ); else if (b instanceof Ooze) ((Ooze) b).set( 8 ); else if (b instanceof Corrosion) ((Corrosion) b).set( 4, 2 ); else if (b instanceof Barkskin) ((Barkskin) b).set( 5, 3 ); else if (b instanceof Healing) ((Healing) b).setHeal( 10, 0.2f, 1 ); } catch (Throwable e){ bug( "버프 걸기 " + q.getSimpleName(), "", e ); } }
	void act( Hero h ) throws Exception {
		Level l = Dungeon.level; next = System.currentTimeMillis() + 15; int c = ri( 100 ); boolean boss = Dungeon.bossLevel();
		if (mode.equals( "levels" ) && c < 45){ explore( h ); return; }
		if (seen( h ).size() < (boss ? 1 : 3) && c < 10 && !(l instanceof ModernLevel)){ spawn( h, boss ? 1 : 3 ); return; }
		if (c < 30){ if (boss && seen( h ).isEmpty()) explore( h ); else hitSomething( h ); }
		else if (c < 62){ ArrayList<Item> b = bag( h ); if (b.size() < 12) for (int i = 0; i < 6; i++) give( h, any( items ) ); if (!b.isEmpty()) useItem( h, any( b ) ); }
		else if (c < 72){ if (ActionIndicator.action != null){ note( "빠른 기술 " + sname( ActionIndicator.action ) ); did( "빠른 기술 " + sname( ActionIndicator.action ).replaceAll( "\\$[0-9]+", "" ) ); if (chance( 50 ) && ActionIndicator.instance != null) tapUi( ActionIndicator.instance ); else ActionIndicator.action.doAction(); } else hitSomething( h ); }
		else if (c < 80){ int cell = near( h, 4 ); if (l.passable[cell] && l.getTransition( cell ) == null){ note( "걸음 " + cell ); did( "걸음" ); GameScene.handleCell( cell ); } }
		else if (c < 84){ note( "쉼" ); did( "쉼" ); if (chance( 70 )) h.rest( false ); else h.search( true ); }
		else if (c < 87) curse( chance( 40 ) || seen( h ).isEmpty() ? h : any( seen( h ) ) );
		else if (c < 93) hud( h );
		else if (c < 96){ explore( h ); }
		else if (c < 97 && boss){ for (Mob m : seen( h )) if (m.properties().contains( Char.Property.BOSS ) && m.isAlive() && m.HP > 2){ note( "보스 체력 깎기 " + sname( m ) ); m.damage( Math.max( 1, m.HT / 5 ), h ); } h.rest( false ); }
		else { Heap p = l.heaps.get( h.pos ); if (p != null){ note( "발밑 " + p.type ); did( "줍기" ); GameScene.handleCell( h.pos ); } else { note( "바닥에 놓기" ); l.drop( item( any( items ) ), h.pos ).sprite.drop(); } } }
	//아무 데나 옮겨 서서 덫·풀·상자·문·계단 옆을 밟아 봄
	void explore( Hero h ) throws Exception { Level l = Dungeon.level; if (l instanceof PrisonBossLevel){ h.rest( false ); return; } ArrayList<Integer> c = new ArrayList<>(); int k = ri( 5 ); if (k == 0) for (Heap p : l.heaps.valueList()) c.add( p.pos ); else if (k == 1){ for (Trap t : l.traps.valueList()) c.add( t.pos ); for (Plant t : l.plants.valueList()) c.add( t.pos ); } else if (k == 2) for (Mob m : l.mobs) if (m.pos >= 0) for (int n : PathFinder.NEIGHBOURS8) if (m.pos + n >= 0 && m.pos + n < l.length()) c.add( m.pos + n ); if (c.isEmpty()) for (int i = 0; i < l.length(); i++) if (l.passable[i]) c.add( i ); int to = -1; for (int t = 0; t < 60 && to == -1; t++){ int q = any( c ); if (l.passable[q] && !l.solid[q] && !l.invalidHeroPos( q ) && Actor.findChar( q ) == null && l.getTransition( q ) == null) to = q; } if (to == -1) return; note( "옮겨 섬 " + to + " 지형 " + l.map[to] ); did( "옮겨 섬" ); h.pos = to; h.sprite.place( to ); l.occupyCell( h ); Dungeon.observe(); GameScene.updateFog(); com.watabou.noosa.Camera.main.snapTo( h.sprite.center() ); h.checkVisibleMobs(); h.rest( false ); }
	void hud( Hero h ) throws Exception { ArrayList<com.shatteredpixel.shatteredpixeldungeon.ui.Button> bs = new ArrayList<>(); buttons( Game.scene(), bs, null ); if (bs.isEmpty()) return; com.shatteredpixel.shatteredpixeldungeon.ui.Button b = any( bs ); note( "화면 단추 " + label( b ) ); did( "화면 단추" ); if (chance( 60 )) tapUi( b ); else press( b ); }

	// ── 아이템 하나씩
	int it = -1, is = 0, itEnd; Class icl; long itAt; ArrayList<String> todo = new ArrayList<>(); static final File MARK = new File( "ap/save/mark.txt" );
	int mark() throws Exception { if (!MARK.exists()) return part; BufferedReader r = new BufferedReader( new FileReader( MARK ) ); int n = Integer.parseInt( r.readLine().trim() ); r.close(); return n; }
	void mark( int n ) throws Exception { FileWriter w = new FileWriter( MARK ); w.write( "" + n ); w.close(); }
	void clean( Hero h ) throws Exception { GameScene.cancelCellSelector(); closeAll(); Level l = Dungeon.level; for (Mob m : l.mobs.toArray( new Mob[0] )) if (l.mobs.size() > 9 && !(m instanceof NPC)){ if (m.sprite != null) m.sprite.killAndErase(); m.destroy(); l.mobs.remove( m ); } if (h.belongings.backpack.items.size() > 14){ ArrayList<Item> r = new ArrayList<>( h.belongings.backpack.items ); Collections.shuffle( r, rnd ); for (int i = 0; i < r.size() - 9; i++) if (!r.get( i ).unique && !(r.get( i ) instanceof com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag)) r.get( i ).detachAll( h.belongings.backpack ); } if (h.buff( LostInventory.class ) != null){ h.buff( LostInventory.class ).detach(); for (Item i : bag( h )) if (i.keptThroughLostInventory()) i.keptThoughLostInvent = false; else if (i instanceof EquipableItem && i.isEquipped( h )) ((EquipableItem) i).activate( h ); h.updateHT( false ); } for (Buff b : h.buffs()) if (b.type == Buff.buffType.NEGATIVE) b.detach(); h.HP = h.HT; }
	void itemStep( Hero h ) throws Exception {
		long now = System.currentTimeMillis(); next = now + 20; if (it == -1) it = mark();
		if (icl == null){ if (it >= items.size()){ it = part; log( "아이템 한 바퀴 끝" ); } icl = items.get( it ); is = 0; itAt = now; note( "── 아이템 " + icl.getSimpleName() ); did( "아이템 종류" ); mark( it + parts );   //튕기면 다음 것부터
			clean( h ); int[] v = { 0, 1, 2 }; for (int q : v){ Item i = (Item) make( icl ); if (q == 1){ i.random(); i.identify( false ); if (i.isUpgradable()) i.level( 1 + ri( 9 ) ); } if (q == 2) i.cursed = i instanceof EquipableItem || i instanceof com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand; String d = i.info(); if (broken( d ) || broken( i.name() )) bug( "문구", "아이템 " + sname( i ) + " " + d, null ); try { i.value(); i.glowing(); i.toString(); i.title(); } catch (Throwable e){ bug( "아이템 속성 " + sname( i ), "", e ); } bundleTest( i ); }
			new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( (Item) make( icl ) ).destroy(); todo = new ArrayList<>(); return; }
		Item mine = null; for (Item i : bag( h )) if (i.getClass() == icl) mine = i;
		if (now - itAt > 14000){ icl = null; it += parts; return; }
		if (is == 0){ is = 1; Item i = item( icl ); if (i.stackable) i.quantity( 6 ); if (!i.collect()) log( "줍지 못함 " + icl.getSimpleName() ); if (seen( h ).size() < 3) spawn( h, 3 ); return; }
		if (is < 26){ is++; if (mine == null){ if (is % 3 == 0 || is < 6){ Item i = item( icl ); if (i.stackable) i.quantity( 6 ); i.collect(); } else hitSomething( h ); return; } if (seen( h ).size() < 2) spawn( h, 2 ); int c = ri( 10 ); if (mine instanceof EquipableItem && !mine.isEquipped( h ) && is < 9 && mine.actions( h ).contains( "EQUIP" )){ note( "장착 " + sname( mine ) ); mine.execute( h, "EQUIP" ); return; } if (c < 6){ String a = null; for (String q : mine.actions( h )) if (!todo.contains( q ) && !q.equals( "DROP" )) a = q; if (a != null){ todo.add( a ); note( "아이템 " + sname( mine ) + " " + a ); mine.execute( h, a ); } else useItem( h, mine ); } else if (c < 9) hitSomething( h ); else { set( null, Item.class, "curUser", h ); ArrayList<Mob> v = seen( h ); if (!v.isEmpty() && !mine.isEquipped( h ) && !mine.unique){ Mob m = any( v ); note( "던짐 " + sname( mine ) + " → " + sname( m ) ); set( null, Item.class, "curItem", mine ); mine.cast( h, m.pos ); } } return; }
		icl = null; it += parts; }

	// ── 몬스터 하나씩
	void mobStep( Hero h ) throws Exception {
		long now = System.currentTimeMillis(); next = now + 20; if (it == -1) it = mark();
		if (icl == null){ if (it >= mobs.size()){ it = part; log( "몹 한 바퀴 끝" ); } icl = mobs.get( it ); is = 0; itAt = now; note( "── 몹 " + icl.getSimpleName() ); did( "몹 종류" ); mark( it + parts ); clean( h ); Level l = Dungeon.level; for (Mob m : l.mobs.toArray( new Mob[0] )){ if (m.sprite != null) m.sprite.killAndErase(); m.destroy(); l.mobs.remove( m ); }
			Mob m = prep( (Mob) make( icl ) ); m.pos = h.pos; if (sname( m ).matches( "VaultLaser|Ratmogrify\\$TransmogRat" )){ icl = null; it += parts; return; } String d = m.name() + " " + m.info(); if (broken( d )) bug( "문구", "몹 " + sname( m ) + " " + d, null ); bundleTest( m ); boolean pl = placed( m ); new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( m ).destroy(); if (pl){ icl = null; it += parts; } return; }
		if (now - itAt > 16000){ icl = null; it += parts; return; }
		if (is % 12 == 0){ Level l = Dungeon.level; ArrayList<Integer> c = new ArrayList<>(); PathFinder.buildDistanceMap( h.pos, l.passable, 4 ); for (int i = 0; i < l.length(); i++) if (PathFinder.distance[i] <= 4 && PathFinder.distance[i] > 0 && Actor.findChar( i ) == null && !l.solid[i] && l.getTransition( i ) == null) c.add( i ); for (int k = 0; k < 2 && !c.isEmpty(); k++){ int cell = c.remove( ri( c.size() ) ); Mob m = prep( (Mob) make( icl ) ); m.pos = cell; if (chance( 80 ) && !(m instanceof NPC)) m.state = m.HUNTING; note( "나타남 " + sname( m ) ); GameScene.add( m ); if (chance( 25 ) && !c.isEmpty()) mob( icl, c.remove( ri( c.size() ) ) ); if (k == 1 && chance( 40 )) Buff.affect( m, Corruption.class ); } is++; return; }
		is++; ArrayList<Mob> v = seen( h ); int c = ri( 100 ); if (is > 38){ for (Mob m : v) if (m.getClass() == icl && m.isAlive()){ note( "쓰러뜨림 " + sname( m ) ); if (chance( 70 )) m.damage( m.HP + m.shielding() + 500, h ); else m.die( h ); } h.rest( false ); if (is > 42){ icl = null; it += parts; } return; }
		if (c < 40) hitSomething( h ); else if (c < 52 && !v.isEmpty()) curse( any( v ) ); else if (c < 60){ note( "쉼" ); h.rest( false ); } else if (c < 80){ ArrayList<Item> b = bag( h ); if (b.size() < 9) for (int i = 0; i < 5; i++) give( h, any( items ) ); useItem( h, any( b ) ); } else if (c < 86 && ActionIndicator.action != null){ note( "빠른 기술 " + sname( ActionIndicator.action ) ); ActionIndicator.action.doAction(); } else if (c < 92 && !v.isEmpty()){ Mob m = any( v ); GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob( m ) ); } else explore( h ); }

	// ── 버프 하나씩
	void buffStep( Hero h ) throws Exception {
		long now = System.currentTimeMillis(); next = now + 20; if (it == -1) it = mark();
		if (icl == null){ if (it >= buffs.size()){ it = part; log( "버프 한 바퀴 끝" ); } icl = buffs.get( it ); if (icl.getName().matches( ".*(RockFall|Tengu\\$.*Ability|StasisBuff|UsedItemTracker|HeapAwareness|MageArts\\$.*|MageCast\\$.*|CircleBack|ChampionStrike|InvertedStrike|RosePossession|ForcedPact\\$Pact|DM300\\$FallingRockBuff|GhoulLifeLink|VaultBossElemental\\$.*|UnstableSpellbook\\$ExploitHandler|DwarfKing\\$Summoning|PrismaticGuard|SuperNovaTracker|BodyForm\\$.*|SpiritForm\\$.*)" )){ icl = null; it += parts; return; } is = 0; itAt = now; did( "버프 종류" ); mark( it + parts ); clean( h ); return; }
		is++; if (is == 1){ note( "── 버프 " + icl.getName().replaceAll( ".*\\.", "" ) ); Buff b = (Buff) make( icl ); try { if (b.attachTo( h )){ if (b.icon() != BuffIndicator.NONE){ String d = b.name() + " " + b.desc(); if (broken( d )) bug( "문구", "버프 " + sname( b ) + " " + d, null ); b.iconFadePercent(); b.iconTextDisplay(); } bundleTest( b ); } } catch (Throwable e){ bug( "버프(영웅) " + sname( b ), "", e ); } if (seen( h ).size() < 2) spawn( h, 2 ); return; }
		if (is == 2 && !seen( h ).isEmpty() && icl.getName().contains( "actors.buffs." ) && !icl.getName().matches( ".*(Mana|ManaArmor|Swordsmanship|KnightGuard|ThrowerBelt|Combo|Momentum|Preparation|MonkEnergy|Berserk|Hunger|Regeneration|LockedFloor|SoulShackle|RosePossession|SparedGrace|CoinFlip.*|ChipBoon.*|LuckyChips|HoldFast|WandMist|InvertedGift.*|StoppedPlace.*|ArtifactRecharge|Recharging)" )){ Mob m = any( seen( h ) ); Buff b = (Buff) make( icl ); try { b.attachTo( m ); } catch (Throwable e){ bug( "버프(몹) " + sname( b ), "", e ); } return; }
		if (is < 9){ if (chance( 60 )) hitSomething( h ); else { h.rest( false ); } return; }
		for (Buff b : h.buffs().toArray( new Buff[0] )) if (b.getClass() == icl) try { b.detach(); } catch (Throwable e){ bug( "버프 떼기 " + sname( b ), "", e ); } icl = null; it += parts; }
}
