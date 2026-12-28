package com.shatteredpixel.shatteredpixeldungeon;

import com.badlogic.gdx.Gdx;
import com.shatteredpixel.shatteredpixeldungeon.actors.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.duelist.ElementalStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.*;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.*;
import com.shatteredpixel.shatteredpixeldungeon.items.keys.*;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.Dart;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.Room;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.ShopRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.Trap;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.windows.*;
import com.watabou.noosa.Game;
import com.watabou.utils.*;
import com.watabou.utils.Random;
import java.lang.reflect.*;
import java.util.*;

//12-29에 더한 것들의 점검: 마법부여·반지(n03_ench), 악마 계약서·유령 보상(p09_contract), 뒤집힌 던전 한 판을 통째로(p01_invrun)
class More {
	static int st = 0, sub = 0; static AutoPlay a;
	static final Class[] ENCH = { Slowing.class, Swift.class, Echoing.class, Energizing.class, Contagious.class };

	static void list( ArrayList<AutoPlay.Sc> l ){
		l.add( new AutoPlay.Sc( "n03_ench", 3, null, false, "ench" ) );
		l.add( new AutoPlay.Sc( "p09_contract", 9, null, false, "contract" ) );
		l.add( new AutoPlay.Sc( "p01_invrun", 1, null, false, "invrun" ) );
	}

	static boolean step( AutoPlay ap, AutoPlay.Sc s, Hero h ) throws Exception {
		a = ap;
		if (s.kind.equals( "ench" )) ench( h ); else if (s.kind.equals( "contract" )) contract( h ); else if (s.kind.equals( "invrun" )) invrun( h ); else return false;
		return true;
	}

	static void ck( boolean ok, String t ){ a.check( ok, t ); }
	static void log( String t ){ AutoPlay.log( t ); }
	static void wait( int ms ){ a.waitUntil = System.currentTimeMillis() + ms; a.lastReal = System.currentTimeMillis(); }
	static void set( Class c, Object o, String n, Object v ) throws Exception { Field f = c.getDeclaredField( n ); f.setAccessible( true ); f.set( o, v ); }
	static Object get( Class c, Object o, String n ) throws Exception { Field f = c.getDeclaredField( n ); f.setAccessible( true ); return f.get( o ); }
	static float r1( double d ){ return Math.round( d * 10 ) / 10f; }
	static Mob foe( int x, int y, int hp ){ Mob m = new Brute(); a.put( m, x, y, hp, false ); return m; }
	static void bare( Char c ){ for (Buff b : c.buffs().toArray( new Buff[0] )) if (b.type == Buff.buffType.NEGATIVE || b instanceof Swift.Rush || b instanceof Recharging || b instanceof ArtifactRecharge) b.detach(); }

	static Mob t0, t1; static float time0; static int hits, swings; static Weapon w0;
	static void ench( Hero h ) throws Exception {
		st++; int k = 0; wait( 600 );
		if (st == ++k){ a.arena( h ); return; }
		if (st == ++k){
			a.clear( h, 0, 0 ); h.lvl = 20; h.STR = 20; t0 = foe( 1, 0, 9000000 ); t1 = foe( 2, 0, 9000000 );
			for (Class c : ENCH) for (int lv : new int[]{ 0, 5, 10 }){
				Longsword w = new Longsword(); w.identify(); w.level( lv ); w.enchantment = (Weapon.Enchantment) Reflection.newInstance( c ); int n = 4000, on = 0, side = 0; float tm = 0, dm = 0, turns = 0;
				for (int i = 0; i < n; i++){ bare( t0 ); bare( t1 ); bare( h ); if (c == Contagious.class && i % 2 == 0){ Buff.affect( t0, Poison.class ).set( 6 ); Buff.prolong( t0, Cripple.class, 4 ); }
					int d = w.enchantment.proc( w, h, t0, 20 ); if (c == Swift.class) h.attackDelay();
					if (c == Slowing.class && t0.buff( Slow.class ) != null){ on++; turns += t0.buff( Slow.class ).cooldown(); } if (c == Swift.class) tm += w.delayFactor( h ); if (c == Energizing.class && h.buff( Recharging.class ) != null){ on++; turns += h.buff( Recharging.class ).cooldown(); }
					if (c == Echoing.class && t0.buff( Echoing.Echo.class ) != null){ on++; int hp = t0.HP; t0.buff( Echoing.Echo.class ).act(); dm += hp - t0.HP; }
					if (c == Contagious.class){ if (i % 2 == 0){ if (t1.buff( Poison.class ) != null && t1.buff( Cripple.class ) != null) side++; } else if (t0.buff( Weakness.class ) != null && t1.buff( Weakness.class ) != null) on++; } }
				log( "ENCH " + new Longsword().enchant( w.enchantment ).name() + " +" + lv + " 발동 " + r1( on * 100f / n ) + "% 옮김 " + r1( side * 200f / n ) + "% 평균 턴 " + r1( turns / Math.max( 1, on ) ) + " 공격 시간 " + r1( tm * 10 / n ) / 10f + " 잔향 피해 " + r1( dm / Math.max( 1, on ) ) + "/20" ); }
			bare( t0 ); bare( t1 ); bare( h );
			String bad = ""; for (Class[] v : new Class[][]{ (Class[]) Weapon.Enchantment.common, (Class[]) Weapon.Enchantment.uncommon, (Class[]) Weapon.Enchantment.rare }) for (Class c : v) bad += " " + c.getSimpleName(); log( "ENCH 목록" + bad );
			for (Class c : ENCH) for (String q : new String[]{ "name", "desc", "elestrike_desc" }) ck( !Messages.get( c, q, "검" ).equals( Messages.NO_TEXT_FOUND ), "글 " + c.getSimpleName() + "." + q );
			Bundle b = new Bundle(); Longsword w = new Longsword(); w.enchant( new Slowing() ); b.put( "w", w ); Bundle z = Bundle.read( new java.io.ByteArrayInputStream( b.toString().replace( "enchantments.Slowing", "enchantments.Blocking" ).getBytes( "UTF-8" ) ) ); w = (Longsword) z.get( "w" ); ck( w.enchantment instanceof Slowing, "예전 저장의 방어 마법 → " + w.enchantment );
			return; }
		if (st == ++k){ // 반지
			for (int lv : new int[]{ 1, 3, 10 }){ h.belongings.ring = null; Ring r = new RingOfTenacity(); r.identify(); r.level( lv - 1 ); r.level( lv ); h.belongings.ring = r; r.activate( h ); String o = ""; for (float p : new float[]{ 1f, 0.75f, 0.5f, 0.25f, 0.05f }){ int hp = h.HP; h.HP = Math.round( h.HT * p ); o += " " + Math.round( p * 100 ) + "%:" + r1( 100 - 100 * RingOfTenacity.damageMultiplier( h ) ); h.HP = hp; } log( "RING 인내 +" + lv + " 체력별 감소%" + o ); drop( h, r );
				r = new RingOfAmbush(); r.identify(); r.level( lv ); h.belongings.ring = r; r.activate( h ); t0.state = t0.SLEEPING; float f1 = RingOfAmbush.damageMultiplier( h, t0 ); log( "RING 급습 +" + lv + " 잠든 적 x" + f1 + " 은신 " + h.stealth() ); drop( h, r );
				r = new RingOfCommand(); r.identify(); r.level( lv ); h.belongings.ring = r; r.activate( h ); t1.alignment = Char.Alignment.ALLY; log( "RING 통솔 +" + lv + " 동료 공격 x" + r1( 100 * RingOfCommand.allyDamage( t1 ) ) / 100 + " 받는 피해 x" + r1( 100 * RingOfCommand.allyResist( t1 ) ) / 100 + " 적 x" + RingOfCommand.allyDamage( t0 ) + " 영웅 x" + RingOfCommand.allyDamage( h ) ); t1.alignment = Char.Alignment.ENEMY; drop( h, r ); }
			TreeMap<String, String> no = new TreeMap<>(); for (Class c : new Class[]{ RingOfTenacity.class, RingOfAmbush.class, RingOfCommand.class }){ Ring r = (Ring) Reflection.newInstance( c ); String i0 = r.info(); r.identify(); r.level( 3 ); String i1 = r.info(); ck( !i0.contains( "!!!" ) && !i1.contains( "!!!" ) && !i1.contains( "%s" ) && !i1.contains( "%%" ), "글 " + r.name() + " " + i1.replace( "\n", " " ) ); }
			t0.state = t0.PASSIVE; h.belongings.ring = new RingOfCommand(); h.belongings.ring.identify(); h.belongings.ring.level( 3 ); GameScene.show( new WndInfoItem( h.belongings.ring ) ); return; }
		if (st == ++k){ a.shot( "ring", 1 ); a.closeAll(); drop( h, (Ring) h.belongings.ring ); Item r = new RingOfAmbush(); r.identify(); r.level( 2 ); GameScene.show( new WndInfoItem( r ) ); return; }
		if (st == ++k){ a.shot( "ring", 2 ); a.closeAll(); w0 = new Longsword(); w0.identify(); w0.level( 10 ); w0.enchant( new Swift() ); h.belongings.weapon = w0; time0 = now(); hits = swings = 0; return; }
		if (st == ++k){ if (swings++ < 60){ st--; wait( 90 ); h.handle( t0.pos ); h.next(); return; } log( "SWIFT 실제로 60번 때리는 데 " + r1( now() - time0 ) + "턴 (+10, 기대 " + r1( 60 * (1 - 0.667 * 13 / 31.0) ) + ")" ); swings = 0; return; }
		if (st == ++k){ if (swings == 0){ Dart d = new Dart(); d.enchant( new Swift() ); d.quantity( 60 ); d.level( 10 ); d.identify(); d.collect(); a.clear( h, -3, 0 ); t0 = foe( 1, 0, 9000000 ); time0 = now(); swings = 1; return; }
			Dart d = h.belongings.getItem( Dart.class ); if (d != null && swings++ < 40){ st--; wait( 120 ); d.cast( h, t0.pos ); return; } log( "SWIFT 다트 " + (swings - 1) + "번 던지는 데 " + r1( now() - time0 ) + "턴" ); sub = 0; return; }
		if (st == ++k){ if (sub < ENCH.length){ st--; a.clear( h, -2, 0 ); t0 = foe( -1, 0, 9000 ); t1 = foe( 1, 0, 9000 ); Longsword w = new Longsword(); w.identify(); w.enchant( (Weapon.Enchantment) Reflection.newInstance( ENCH[sub] ) ); h.belongings.weapon = w; a.arm( h, new ElementalStrike(), 2 ); a.film( "strike" + sub, 4 ); a.art( h, t0.pos ); sub++; swings = -1; wait( 1500 ); st += 1; } return; }
		if (st == ++k){ a.live = 0; log( "STRIKE " + ENCH[sub - 1].getSimpleName() + " 맞은 적 " + bs( t0 ) + " 뒤의 적 " + bs( t1 ) + " 영웅 " + bs( h ) + " 체력 " + t0.HP + "," + t1.HP ); if (sub < ENCH.length) st -= 2; return; }
		if (st == ++k){ GameScene.show( new WndInfoItem( h.belongings.weapon ) ); return; }
		if (st == ++k){ a.shot( "wep", 1 ); a.closeAll(); log( "ENCH 문제 " + a.pBad ); st = 0; a.next(); }
	}
	static void drop( Hero h, Ring r ){ for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Ring.RingBuff) b.detach(); h.belongings.ring = null; }
	static float now(){ return Actor.now(); }
	static String bs( Char c ){ String r = ""; for (Buff b : c.buffs()) if (!(b instanceof Hunger || b instanceof Regeneration)) r += " " + b.getClass().getSimpleName() + (b instanceof FlavourBuff ? r1( b.cooldown() ) : ""); return r; }

	// ── 악마 계약서와 유령의 보상
	static DemonContract dc; static Mob dm; static Ghost gh; static Item up; static int lv0;
	static void contract( Hero h ) throws Exception {
		st++; int k = 0; wait( 900 );
		if (st == ++k){ a.arena( h ); return; }
		if (st == ++k){ a.clear( h, 0, 0 ); h.lvl = 12; h.belongings.misc = null; DemonContract v = new DemonContract(); ck( v.desc().equals( Messages.get( v, "desc_void" ) ), "퀘스트 전 설명" );
			set( Imp.Quest.class, null, "spawned", true ); set( Imp.Quest.class, null, "given", true ); set( Imp.Quest.class, null, "completed", true ); set( Imp.Quest.class, null, "contract", false ); set( Imp.Quest.class, null, "oldQuest", false ); set( Imp.Quest.class, null, "reward", null );
			Imp i = new Imp(); i.pos = a.at( 2, 0 ); GameScene.add( i ); Dungeon.observe(); a.restLeft = 2; return; }
		if (st == ++k){ if (a.resting( h )){ st--; return; } Heap p = Dungeon.level.heaps.get( h.pos ); ck( p != null && p.peek() instanceof DemonContract, "임프가 계약서를 건넴 " + (p == null ? "없음" : p.peek().name()) ); a.shot( "imp", 1 ); if (p != null){ dc = (DemonContract) p.pickUp(); dc.collect(); } else { dc = new DemonContract(); dc.collect(); } dc.doEquip( h ); return; }
		if (st == ++k){ // 레벨마다 60번씩
			for (int lv : new int[]{ 10, 14, 15, 18, 19, 25, 30 }){ h.lvl = lv; TreeMap<String, Integer> n = new TreeMap<>(); TreeMap<String, String> d = new TreeMap<>(); Method roll = DemonContract.class.getDeclaredMethod( "roll", int.class ); roll.setAccessible( true );
				for (int i = 0; i < 400; i++){ Class c = (Class) roll.invoke( null, lv ); Integer q = n.get( c.getSimpleName() ); n.put( c.getSimpleName(), q == null ? 1 : q + 1 ); if (q == null){ Mob m = (Mob) Reflection.newInstance( c ); int ht = m.HT; DemonContract.Pact p = new DemonContract.Pact(); set( DemonContract.Pact.class, p, "baseHT", ht ); p.attachTo( m ); Method se = DemonContract.Pact.class.getDeclaredMethod( "settle", boolean.class ); se.setAccessible( true ); se.invoke( p, true ); float x = 0; for (int j = 0; j < 300; j++) x += m.damageRoll() * AscensionChallenge.statModifier( m ); d.put( c.getSimpleName(), m.HT + "/" + ht + " 공격 " + r1( x / 300 ) + " 명중 x" + r1( 100 * InvertedDungeon.modifier( m, InvertedDungeon.ACC ) ) + "%" ); } }
				log( "PACT 레벨 " + lv + " " + n + " " + d ); }
			h.lvl = 12; dc.execute( h, "SIGN" ); return; }
		if (st == ++k){ dm = dc.demon(); ck( dm != null && dm.alignment == Char.Alignment.ALLY, "서명하면 동료 " + (dm == null ? "없음" : dm.name() + " " + dm.HP + "/" + dm.HT) + " 충전 " + dc.status() ); a.shot( "demon", 1 ); GameScene.show( new WndUseItem( null, dc ) ); return; }
		if (st == ++k){ a.shot( "wnd", 1 ); a.closeAll(); for (int x = 3; x < 6; x++){ Mob m = new Golem(); m.pos = a.at( x, x - 4 ); GameScene.add( m ); m.beckon( h.pos ); } lv0 = dc.level(); a.film( "fight", 6 ); a.restLeft = 45; return; }
		if (st == ++k){ if (a.resting( h )){ st--; h.HP = h.HT; return; } a.live = 0; log( "PACT 45턴 싸움 뒤" + a.all() + " 악마 " + (dc.demon() == null ? "쓰러짐" : "" + dc.demon().HP) + " 경험 " + get( Artifact.class, dc, "exp" ) + " 강화 " + dc.level() ); a.clear( h, 0, 0 );
			set( Artifact.class, dc, "charge", 100 ); set( DemonContract.class, dc, "demonID", 0 ); h.lvl = 25; dc.execute( h, "SIGN" ); return; }
		if (st == ++k){ dm = dc.demon(); ck( dm != null, "다시 서명 " + (dm == null ? "" : dm.name() + " " + dm.HT) ); if (dm == null){ dm = new Succubus(); } dm.pos = a.at( 5, 4 ); dm.sprite.place( dm.pos ); Mob.holdAllies( Dungeon.level ); ck( !Dungeon.level.mobs.contains( dm ), "멀리 있어도 층을 따라옴" ); Mob.restoreAllies( Dungeon.level, h.pos ); a.reload(); return; }
		if (st == ++k){ h = Dungeon.hero; dc = h.belongings.getItem( DemonContract.class ); dm = dc.demon(); ck( dm != null && dm.alignment == Char.Alignment.ALLY, "불러오기 뒤 동료 " + (dm == null ? "없음" : dm.name() + " " + dm.HP + "/" + dm.HT + " " + dm.alignment) ); if (dm != null){ dm.pos = far( h ); dm.sprite.place( dm.pos ); dc.execute( h, "CALL" ); } return; }
		if (st == ++k){ ck( dm != null && Dungeon.level.adjacent( dm.pos, h.pos ), "불러오면 곁으로" ); dm.HP = dm.HT / 2; dc.execute( h, "BREAK" ); return; }
		if (st == ++k){ a.shot( "break", 1 ); a.opt( 0 ); return; }
		if (st == ++k){ ck( dc.demon() == null && !Dungeon.level.mobs.contains( dm ), "파기 뒤 사라짐, 충전 " + dc.status() ); h.heroClass = HeroClass.COLLECTOR; set( Artifact.class, dc, "charge", 100 ); dc.execute( h, "SIGN" ); return; }
		if (st == ++k){ dm = dc.demon(); log( "PACT 설명 " + dc.info().replace( "\n", " " ) ); int hp = dm.HP; h.HP = 0; h.die( new Rat() ); ck( h.isAlive() && h.HP == Math.max( 1, hp / 2 ) && dc.demon() == null, "대신 치르는 값: 체력 " + h.HP + " (악마 " + hp + ")" ); h.heroClass = HeroClass.WARRIOR; h.HP = h.HT; return; }
		if (st == ++k){ a.closeAll(); a.arena( h ); a.clear( h, 0, 0 ); gh = new Ghost(); gh.pos = a.at( 1, 0 ); GameScene.add( gh ); set( Ghost.Quest.class, null, "spawned", true ); set( Ghost.Quest.class, null, "given", true ); set( Ghost.Quest.class, null, "processed", true ); set( Ghost.Quest.class, null, "type", 2 );
			up = new Longsword(); up.identify(); up.level( 3 ); up.collect(); new Food().collect(); GameScene.show( new WndSadGhost( gh, 2 ) ); return; }
		if (st == ++k){ a.shot( "ghost", 1 ); Window w = a.top(); Field f = WndSadGhost.class.getDeclaredField( "upgradeSelector" ); f.setAccessible( true ); GameScene.selectItem( (WndBag.ItemSelector) f.get( w ) ); return; }
		if (st == ++k){ a.shot( "ghost", 2 ); Window w = a.top(); Object sel = null; for (Class c = w.getClass(); c != null && sel == null; c = c.getSuperclass()) for (Field f : c.getDeclaredFields()) if (WndBag.ItemSelector.class.isAssignableFrom( f.getType() )){ f.setAccessible( true ); sel = f.get( w ); } w.hide(); ((WndBag.ItemSelector) sel).onSelect( up ); return; }
		if (st == ++k){ a.shot( "ghost", 3 ); a.opt( 0 ); return; }
		if (st == ++k){ ck( up.level() == 4 && !gh.isAlive() && a.top() == null, "유령의 보상: +" + up.level() + " 유령 " + gh.isAlive() + " 퀘스트 " + Ghost.Quest.completed() + " 창 " + a.top() ); a.shot( "ghost", 4 ); log( "PACT 문제 " + a.pBad ); st = 0; a.next(); }
	}
	static int far( Hero h ){ int b = h.pos; for (int i = 0; i < Dungeon.level.length(); i++) if (Dungeon.level.passable[i] && Actor.findChar( i ) == null && Dungeon.level.distance( i, h.pos ) > Dungeon.level.distance( b, h.pos )) b = i; return b; }

	// ── 뒤집힌 던전 한 판을 층 차례대로 만들어 셈
	static void invrun( Hero h ) throws Exception {
		st++; wait( 900 ); if (st == 1){ Dungeon.hero.lvl = 1; return; }
		Level keep = Dungeon.level; Object live = Game.scene(); AutoPlay.scene( null ); int runs = 16; TreeMap<String, int[]> sum = new TreeMap<>(); TreeMap<String, Integer> bad = new TreeMap<>(); HashMap<String, Integer> rooms = new HashMap<>();
		Method reset = null;
		for (int r = 0; r < runs; r++){
			Dungeon.challenges = Challenges.INVERTED_DUNGEON; Dungeon.seed = 77000 + r * 131; Dungeon.branch = 0; Dungeon.LimitedDrops.reset(); Dungeon.chapters.clear(); Statistics.reset(); Ghost.Quest.reset(); Wandmaker.Quest.reset(); Blacksmith.Quest.reset(); Imp.Quest.reset(); Generator.fullReset(); Generator.dropRose(); SpecialReset(); Routes.caves = Routes.Caves.values()[r % Routes.Caves.values().length];
			String line = ""; int up = 0, st0 = 0, food = 0, heal = 0, shops = 0; String quests = "";
			for (int d = 1; d <= 25; d++){ Dungeon.depth = d; Dungeon.level = null; h.pos = 0; h.lvl = Math.min( 30, 1 + d ); Level l;
				try { l = Dungeon.newLevel(); } catch (Throwable e){ add( bad, "층 " + d + " 만들기 " + e + " " + e.getStackTrace()[0] ); continue; }
				Dungeon.level = l; int u = 0, s = 0, f = 0, he = 0, q = 0; boolean shop = false; ArrayList<Item> all = new ArrayList<>(); int iron = 0, gold = 0, cry = 0;
				for (Heap p : l.heaps.valueList()){ if (p.type == Heap.Type.FOR_SALE) shop = true; for (Item i : p.items) if (p.type != Heap.Type.FOR_SALE) all.add( i ); if (p.type == Heap.Type.LOCKED_CHEST) gold--; if (p.type == Heap.Type.CRYSTAL_CHEST) cry--; }
				for (Mob m : l.mobs){ if (m instanceof Mimic && ((Mimic) m).items != null) all.addAll( ((Mimic) m).items ); if (m instanceof Shopkeeper) shop = true; if (m instanceof Ghost || m instanceof Imp || m instanceof Blacksmith || m instanceof Wandmaker) quests += " " + InvertedDungeon.floor() + "층 " + m.getClass().getSimpleName();
					if (m instanceof Mob && m.HT <= 0) add( bad, "체력 0 " + m.getClass().getSimpleName() ); if (!l.passable[m.pos] && !l.avoid[m.pos] && !(m instanceof NPC) && m.properties().contains( Char.Property.IMMOVABLE ) == false && !m.flying) add( bad, d + " 벽 속 몹 " + m.getClass().getSimpleName() ); }
				for (Item i : all){ if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade) u += i.quantity(); if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfStrength) s += i.quantity(); if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.food.Food) f++; if (i instanceof com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing) he++; if (i instanceof IronKey) iron++; if (i instanceof GoldenKey) gold++; if (i instanceof CrystalKey) cry++; if (i instanceof DriedRose) add( bad, "메마른 장미가 나옴" ); if (i instanceof Key && ((Key) i).depth != d) add( bad, d + " 열쇠의 층이 다름 " + ((Key) i).depth ); }
				int locked = 0, cd = 0; for (int i = 0; i < l.length(); i++){ if (l.map[i] == Terrain.LOCKED_DOOR) locked++; if (l.map[i] == Terrain.CRYSTAL_DOOR) cd++; }
				if (!Dungeon.bossLevel( d ) && iron < locked) add( bad, d + "(" + InvertedDungeon.floor() + "층) 쇠 열쇠 " + iron + " < 잠긴 문 " + locked + " " + l.getClass().getSimpleName() ); if (gold < 0) add( bad, d + " 금 열쇠 모자람 " + gold ); if (cry < 0 && cd == 0) add( bad, d + " 수정 열쇠 모자람 " + cry );
				boolean want = d == 6 || InvertedDungeon.shopLevel( d ); if (shop != want) add( bad, d + "(" + InvertedDungeon.floor() + "층) 상점 " + shop + " 기대 " + want );
				LevelTransition in = l.getTransition( LevelTransition.Type.REGULAR_ENTRANCE ), out = l.getTransition( LevelTransition.Type.REGULAR_EXIT ); if (in == null) add( bad, d + " 들어온 계단 없음" ); if (out == null) add( bad, d + " 올라갈 계단 없음 " + l.getClass().getSimpleName() ); else if (out.destDepth != d + 1 && d < 25) add( bad, d + " 올라갈 계단이 " + out.destDepth + "로" ); if (in != null && in.destDepth != d - 1) add( bad, d + " 내려갈 계단이 " + in.destDepth + "로" );
				if (in != null && out != null && !Dungeon.bossLevel( d ) && d > 1){ boolean[] ok = new boolean[l.length()]; for (int i = 0; i < ok.length; i++){ int t = l.map[i]; ok[i] = l.passable[i] || (l.avoid[i] && !l.solid[i] && !l.pit[i]) || t == Terrain.DOOR || t == Terrain.SECRET_DOOR || t == Terrain.EXIT || t == Terrain.ENTRANCE; Trap tr = l.traps.get( i ); if (tr != null) ok[i] = true; } PathFinder.setMapSize( l.width(), l.height() ); PathFinder.buildDistanceMap( in.cell(), ok ); if (PathFinder.distance[out.cell()] == Integer.MAX_VALUE) add( bad, d + "(" + InvertedDungeon.floor() + "층) 계단 사이 길이 끊김 " + l.getClass().getSimpleName() + " 씨앗 " + Dungeon.seed ); else { int[] v = v( sum, "길이" ); v[d] += PathFinder.distance[out.cell()]; } }
				v( sum, "강화" )[d] += u; v( sum, "힘" )[d] += s; v( sum, "음식" )[d] += f; v( sum, "치유" )[d] += he; v( sum, "물건" )[d] += all.size(); v( sum, "몹" )[d] += l.mobs.size(); up += u; st0 += s; food += f; heal += he; if (shop) shops++;
				if (l.width() * l.height() > 0 && r == 0) log( "INV " + d + " (화면 " + InvertedDungeon.floor() + "층) " + l.getClass().getSimpleName() + " " + l.width() + "x" + l.height() + " 느낌 " + l.feeling + " 몹 " + l.mobs.size() ); }
			log( "RUN " + r + " " + Routes.caves + " 강화 " + up + " 힘 " + st0 + " 음식 " + food + " 치유 " + heal + " 상점 " + shops + " 퀘스트:" + quests ); }
		for (Map.Entry<String, int[]> e : sum.entrySet()){ String o = ""; for (int d = 1; d <= 25; d++) o += " " + r1( e.getValue()[d] / (float) runs ); log( "SUM " + e.getKey() + o ); }
		for (Map.Entry<String, Integer> e : bad.entrySet()) log( "문제 " + e.getValue() + "번 " + e.getKey() ); log( "INVRUN 문제 갈래 " + bad.size() );
		Dungeon.level = keep; st = 0; a.finishAll();
	}
	static void SpecialReset(){ com.shatteredpixel.shatteredpixeldungeon.levels.rooms.secret.SecretRoom.initForRun(); com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.SpecialRoom.initForRun(); }
	static int[] v( TreeMap<String, int[]> m, String k ){ int[] v = m.get( k ); if (v == null) m.put( k, v = new int[31] ); return v; }
	static void add( TreeMap<String, Integer> m, String k ){ Integer n = m.get( k ); m.put( k, n == null ? 1 : n + 1 ); }
}
