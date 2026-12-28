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
		l.add( new AutoPlay.Sc( "n03_charge", 3, null, false, "charge" ) );
		l.add( new AutoPlay.Sc( "n03_poker", 3, null, false, "poker" ) );
		l.add( new AutoPlay.Sc( "n03_libgen", 3, null, false, "libgen" ) ); l.add( new AutoPlay.Sc( "n03_libshow", 3, null, false, "libshow" ) ); l.add( new AutoPlay.Sc( "n03_libmob", 3, null, false, "libmob" ) );
		for (int i = 0; i < 4; i++){ l.add( new AutoPlay.Sc( "n03_libboss" + i, 3, null, false, "libboss" ) ); l.add( new AutoPlay.Sc( "n03_libboss" + i + "S", 3, null, true, "libboss" ) ); }
	}

	static boolean step( AutoPlay ap, AutoPlay.Sc s, Hero h ) throws Exception {
		a = ap;
		if (s.kind.equals( "charge" )) charge( h ); else if (s.kind.equals( "libgen" )) libgen( h ); else if (s.kind.equals( "libshow" )) libshow( h ); else if (s.kind.equals( "libmob" )) libmob( h ); else if (s.kind.equals( "libboss" )) libboss( h, s ); else if (s.kind.equals( "ench" )) ench( h ); else if (s.kind.equals( "contract" )) contract( h ); else if (s.kind.equals( "invrun" )) invrun( h ); else if (s.kind.equals( "poker" )) poker( h ); else return false;
		return true;
	}

	static void later( String tag, int ms ){ a.film( tag, 1 ); a.live = System.currentTimeMillis() + ms; }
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
			a.clear( h, 0, 0 ); h.lvl = 20; h.STR = 20; t0 = foe( 1, 0, 9000000 ); t1 = foe( 2, 0, 9000000 ); t0.sprite.visible = t1.sprite.visible = false;
			for (Class c : ENCH) for (int lv : new int[]{ 0, 5, 10 }){
				Longsword w = new Longsword(); w.identify(); w.level( lv ); w.enchantment = (Weapon.Enchantment) Reflection.newInstance( c ); int n = 4000, on = 0, side = 0; float tm = 0, dm = 0, turns = 0;
				for (int i = 0; i < n; i++){ bare( t0 ); bare( t1 ); bare( h ); if (c == Contagious.class && i % 2 == 0){ Buff.affect( t0, Poison.class ).set( 6 ); Buff.prolong( t0, Cripple.class, 4 ); }
					int d = w.enchantment.proc( w, h, t0, 20 ); if (c == Swift.class) h.attackDelay();
					if (c == Slowing.class && t0.buff( Slow.class ) != null){ on++; turns += t0.buff( Slow.class ).cooldown(); } if (c == Swift.class) tm += w.delayFactor( h ); if (c == Energizing.class && h.buff( Recharging.class ) != null){ on++; turns += h.buff( Recharging.class ).cooldown(); }
					if (c == Echoing.class && t0.buff( Echoing.Echo.class ) != null){ on++; int hp = t0.HP; t0.buff( Echoing.Echo.class ).act(); dm += hp - t0.HP; }
					if (c == Contagious.class){ if (i % 2 == 0){ if (t1.buff( Poison.class ) != null && t1.buff( Cripple.class ) != null) side++; } else if (t0.buff( Weakness.class ) != null && t1.buff( Weakness.class ) != null) on++; } }
				log( "ENCH " + new Longsword().enchant( w.enchantment ).name() + " +" + lv + " 발동 " + r1( on * 100f / n ) + "% 옮김 " + r1( side * 200f / n ) + "% 평균 턴 " + r1( turns / Math.max( 1, on ) ) + " 공격 시간 " + r1( tm * 10 / n ) / 10f + " 잔향 피해 " + r1( dm / Math.max( 1, on ) ) + "/20" ); }
			t0.sprite.visible = t1.sprite.visible = true; bare( t0 ); bare( t1 ); bare( h );
			String bad = ""; for (Class[] v : new Class[][]{ (Class[]) Weapon.Enchantment.common, (Class[]) Weapon.Enchantment.uncommon, (Class[]) Weapon.Enchantment.rare }) for (Class c : v) bad += " " + c.getSimpleName(); log( "ENCH 목록" + bad );
			for (Class c : ENCH) for (String q : new String[]{ "name", "desc", "elestrike_desc" }) ck( !Messages.get( c, q, "검" ).equals( Messages.NO_TEXT_FOUND ), "글 " + c.getSimpleName() + "." + q );
			Bundle b = new Bundle(); Longsword w = new Longsword(); w.enchant( new Slowing() ); b.put( "w", w ); Bundle z = Bundle.read( new java.io.ByteArrayInputStream( b.toString().replace( "enchantments.Slowing", "enchantments.Blocking" ).getBytes( "UTF-8" ) ) ); w = (Longsword) z.get( "w" ); ck( w.enchantment instanceof Slowing, "예전 저장의 방어 마법 → " + w.enchantment );
			return; }
		if (st == ++k){ // 반지
			for (int lv : new int[]{ 1, 3, 10 }){ h.belongings.ring = null; Ring r = new RingOfTenacity(); r.identify(); r.level( lv - 1 ); r.level( lv ); h.belongings.ring = r; r.activate( h ); String o = ""; for (float p : new float[]{ 1f, 0.75f, 0.5f, 0.25f, 0.05f }){ int hp = h.HP; h.HP = Math.round( h.HT * p ); o += " " + Math.round( p * 100 ) + "%:" + r1( 100 - 100 * RingOfTenacity.damageMultiplier( h ) ); h.HP = hp; } log( "RING 인내 +" + lv + " 체력별 감소%" + o ); drop( h, r );
				r = new RingOfAmbush(); r.identify(); r.level( lv ); h.belongings.ring = r; r.activate( h ); t0.state = t0.SLEEPING; float f1 = RingOfAmbush.damageMultiplier( h, t0 ); log( "RING 급습 +" + lv + " 잠든 적 x" + f1 + " 은신 " + h.stealth() ); drop( h, r );
r = new RingOfFocus(); r.identify(); r.level( lv ); h.belongings.ring = r; r.activate( h ); String fo = ""; for (int i = 0; i < 7; i++){ fo += " " + r1( 100 * RingOfFocus.damageMultiplier( h, t0 ) ) / 100; RingOfFocus.onHit( h, t0 ); } fo += " 다른 적 " + RingOfFocus.damageMultiplier( h, t1 ); RingOfFocus.onHit( h, t1 ); fo += " 바꾼 뒤 " + r1( 100 * RingOfFocus.damageMultiplier( h, t1 ) ) / 100 + "/" + RingOfFocus.damageMultiplier( h, t0 ); log( "RING 몰입 +" + lv + fo + " " + h.buff( RingOfFocus.Streak.class ).desc().replace( "\n", " " ) ); drop( h, r ); }
			TreeMap<String, String> no = new TreeMap<>(); for (Class c : new Class[]{ RingOfTenacity.class, RingOfAmbush.class, RingOfFocus.class }){ Ring r = (Ring) Reflection.newInstance( c ); String i0 = r.info(); r.identify(); r.level( 3 ); String i1 = r.info(); ck( !i0.contains( "!!!" ) && !i1.contains( "!!!" ) && !i1.contains( "%s" ) && !i1.contains( "%%" ), "글 " + r.name() + " " + i1.replace( "\n", " " ) ); }
			t0.state = t0.PASSIVE; h.belongings.ring = new RingOfFocus(); h.belongings.ring.identify(); h.belongings.ring.level( 3 ); GameScene.show( new WndInfoItem( h.belongings.ring ) ); return; }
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
		if (st == ++k){ a.clear( h, 0, 0 ); h.lvl = 12; h.belongings.misc = null; int c0 = Dungeon.challenges; Dungeon.challenges = 0; DemonContract v = new DemonContract(); ck( v.desc().equals( Messages.get( v, "desc_void" ) ), "보통 던전에서는 효력이 없음" ); Dungeon.challenges = c0;
			int[] c = new int[4]; int ch = Dungeon.challenges; for (int inv = 0; inv < 2; inv++){ Dungeon.challenges = inv == 1 ? Challenges.INVERTED_DUNGEON : 0; for (int r = 0; r < 60; r++){ Generator.fullReset(); for (int i = 0; i < 30; i++){ Artifact q = Generator.randomArtifact(); if (q == null) break; if (q instanceof DemonContract) c[inv * 2]++; if (q instanceof DriedRose) c[inv * 2 + 1]++; } } } Dungeon.challenges = ch; Generator.fullReset();
			ck( c[0] == 0 && c[1] == 60 && c[2] == 60 && c[3] == 0, "보통 던전 60판: 계약서 " + c[0] + " 장미 " + c[1] + " / 뒤집힌 던전 60판: 계약서 " + c[2] + " 장미 " + c[3] ); Dungeon.challenges |= Challenges.INVERTED_DUNGEON; ck( Generator.removeArtifact( DemonContract.class ), "수집가 등이 이미 가진 계약서를 빼기" ); Generator.fullReset(); return; }
		if (st == ++k){ dc = new DemonContract(); dc.identify(); dc.cursed = false; dc.collect(); ck( !dc.desc().equals( Messages.get( dc, "desc_void" ) ), "뒤집힌 던전에서 효력이 있음" ); dc.doEquip( h ); return; }
		if (st == ++k){ // 레벨마다 60번씩
			for (int lv : new int[]{ 1, 3, 6, 10, 15, 19, 25, 30 }){ h.lvl = lv; TreeMap<String, Integer> n = new TreeMap<>(); TreeMap<String, String> d = new TreeMap<>(); Method roll = DemonContract.class.getDeclaredMethod( "roll", int.class ); roll.setAccessible( true );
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
			Dungeon.challenges = Challenges.INVERTED_DUNGEON; Dungeon.seed = 77000 + r * 131; Dungeon.branch = 0; Dungeon.LimitedDrops.reset(); Dungeon.chapters.clear(); Statistics.reset(); Ghost.Quest.reset(); Wandmaker.Quest.reset(); Blacksmith.Quest.reset(); Imp.Quest.reset(); Generator.fullReset(); SpecialReset(); Routes.caves = Routes.Caves.values()[r % Routes.Caves.values().length];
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

	// ── 도박사 쇼다운·야바위, 개발자 상자의 전용 장비
	static ArrayList<Mob> pf = new ArrayList<>(); static int pg;
	static com.watabou.noosa.Group view( Object w, int i ) throws Exception { return null; }
	static void click( Object w, String field ) throws Exception { Object b = get( w.getClass(), w, field ); Method m = null; for (Class c = b.getClass(); m == null; c = c.getSuperclass()) try { m = c.getDeclaredMethod( "onClick" ); } catch (NoSuchMethodException e){ } m.setAccessible( true ); m.invoke( b ); }
	static void poker( Hero h ) throws Exception {
		st++; int k = 0; wait( 900 ); Class SD = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.class;
		if (st == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); wait( 4000 ); return; }
		if (st == ++k){ a.arena( h ); a.clear( h, 0, 0 ); h.lvl = 24; int[] n = new int[9]; int[] su = new int[4]; long d = 0; int T = 300000;
			for (int i = 0; i < T; i++){ ArrayList<com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.Card> q = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.deck( h ); com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.Card[] c = new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.Card[5]; for (int j = 0; j < 5; j++) c[j] = q.remove( 0 );
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.Hand x = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.judge( c ); if (i % 2 == 1){ for (int j = 0; j < 5; j++) if (!x.made.contains( c[j] )) c[j] = q.remove( 0 ); x = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.judge( c ); d += x.rank.min + x.rank.max; su[x.key.suit]++; } else n[x.rank.ordinal()]++; }
			String o = ""; double[] want = { 50.12, 42.26, 4.754, 2.113, 0.392, 0.1965, 0.1441, 0.024, 0.0015 }; for (int i = 0; i < 9; i++) o += " " + com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown.Rank.values()[i] + " " + Math.round( n[i] * 20000000f / T / 100 ) / 1000f + "%(" + want[i] + ")"; log( "POKER 처음 패" + o ); log( "POKER 교환 뒤 평균 피해 " + r1( d / (double) T ) + " 문양 " + Arrays.toString( su ) );
			for (int i = 0; i < 3; i++) pf.add( foe( i == 0 ? 2 : i == 1 ? -3 : 1, i == 2 ? 3 : i - 1, 200 ) ); Dungeon.observe(); a.arm( h, new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown(), 2 ); a.art( h, -1 ); return; }
		if (st == ++k){ a.shot( "ready", 1 ); fit( "쇼다운 시작" ); log( "POKER 충전 전 " + a.cloth.charge ); click( a.top(), "left" ); wait( 1600 ); return; }
		if (st == ++k){ a.shot( "dealt", 1 ); fit( "쇼다운 받은 패" ); ck( a.cloth.charge < 100, "패를 받으면 충전을 씀 " + a.cloth.charge ); Object[] v = (Object[]) get( a.top().getClass(), a.top(), "views" ); for (int i : new int[]{ 1, 3 }){ Method m = v[i].getClass().getDeclaredMethod( "tap" ); m.setAccessible( true ); m.invoke( v[i] ); } return; }
		if (st == ++k){ a.shot( "picked", 1 ); fit( "쇼다운 고름" ); click( a.top(), "left" ); wait( 1300 ); return; }
		if (st == ++k){ a.shot( "swapped", 1 ); fit( "쇼다운 교환 뒤" ); a.film( "throw", 5 ); click( a.top(), "right" ); wait( 1800 ); return; }
		if (st == ++k){ a.live = 0; String o = ""; int hurt = 0; for (Mob m : pf){ o += " " + m.HP + "/" + m.HT + bs( m ); if (m.HP < m.HT) hurt++; } ck( hurt == 3 && a.top() == null, "카드가 세 적을 모두 맞힘" + o ); a.clear( h, 0, 0 ); a.art( h, -1 ); return; }
		if (st == ++k){ ck( a.top() == null || a.top() instanceof WndMessage == false, "적이 없으면 창이 열리지 않음 " + a.top() ); a.closeAll(); pf.clear(); for (int i = 0; i < 2; i++){ Mob m = new Brute(); a.put( m, 2 + i, i, 60, true ); m.defenseSkill = 0; pf.add( m ); } Dungeon.observe(); a.arm( h, new com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.ShellGame(), 4 ); a.film( "shell", 14 ); a.cloth.charge = 100; a.art( h, a.at( -4, 0 ) ); return; }
		if (st == ++k){ String o = ""; int c = 0; for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.ShellGame.FaceCard) c++; for (Mob m : pf) o += " " + m.name() + "→" + (get( Mob.class, m, "enemy" ) == null ? "없음" : ((Char) get( Mob.class, m, "enemy" )).name()); ck( c == 4 && h.pos == a.at( -4, 0 ), "야바위 카드 " + c + "장, 영웅 " + a.xy( h.pos ) + " 은신 " + h.invisible + o ); a.restLeft = 9; return; }
		if (st == ++k){ if (a.resting( h )){ st--; return; } a.live = 0; String o = ""; for (Mob m : Dungeon.level.mobs) o += " " + m.name() + m.HP + "/" + m.HT + bs( m ); int c = 0; for (Mob m : Dungeon.level.mobs) if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.ShellGame.FaceCard) c++; ck( c == 0, "8턴 뒤 카드가 없음" + o ); a.clear( h, 0, 0 );
			for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility b : HeroClass.GAMBLER.armorAbilities()) log( "POKER 능력 " + b.name() + " | " + b.shortDesc().replace( "\n", " " ) );
			Item cr = new KingsCrown(); GameScene.show( new WndChooseAbility( (KingsCrown) cr, a.cloth, h ) ); return; }
		if (st == ++k){ a.shot( "choose", 1 ); a.closeAll(); GameScene.show( new WndInfoArmorAbility( HeroClass.GAMBLER, HeroClass.GAMBLER.armorAbilities()[1] ) ); return; }
		if (st == ++k){ a.shot( "info", 1 ); fit( "쇼다운 설명" ); a.closeAll(); GameScene.show( new WndInfoArmorAbility( HeroClass.GAMBLER, HeroClass.GAMBLER.armorAbilities()[2] ) ); return; }
		if (st == ++k){ a.shot( "info", 2 ); fit( "야바위 설명" ); a.closeAll(); for (Talent t : new Talent[]{ Talent.BOTTOM_DEAL, Talent.HIGH_STAKES, Talent.RAKE_IN, Talent.EXTRA_SHELLS, Talent.JOKER_BOMB, Talent.SHELL_FEINT }) ck( !t.title().contains( "!!!" ) && !t.desc().contains( "!!!" ) && !t.desc().contains( "%%" ), "특성 " + t.title() + ": " + t.desc().replace( "\n", " " ) );
			set( DevChest.WndDevChest.class, null, "catIdx", 999 ); Window w = new DevChest.WndDevChest(); ArrayList cats = (ArrayList) get( DevChest.WndDevChest.class, w, "cats" ); set( DevChest.WndDevChest.class, null, "catIdx", cats.size() - 1 ); pg = 0; GameScene.show( new DevChest.WndDevChest() ); return; }
		if (st == ++k){ Window w = a.top(); Method pc = DevChest.WndDevChest.class.getDeclaredMethod( "pageCount" ); pc.setAccessible( true ); int n = (Integer) pc.invoke( w ); a.shot( "dev", 9 ); fit( "개발자 상자 " + pg ); if (++pg < n){ st--; set( DevChest.WndDevChest.class, null, "page", pg ); Method r = DevChest.WndDevChest.class.getDeclaredMethod( "refresh" ); r.setAccessible( true ); r.invoke( w ); return; }
			Method ex = DevChest.class.getDeclaredMethod( "exclusives" ), gv = null; ex.setAccessible( true ); for (Method m : DevChest.class.getDeclaredMethods()) if (m.getName().equals( "give" )) gv = m; gv.setAccessible( true ); String o = ""; int c = 0; for (Object p : (ArrayList) ex.invoke( null )){ try { o += ", " + gv.invoke( null, p, 1, 0 ); c++; } catch (Throwable e){ ck( false, "꺼내기 " + e.getCause() ); } } log( "DEV 전용 장비 " + c + "가지" + o ); a.closeAll(); return; }
		if (st == ++k){ TreeMap<String, Integer> dup = new TreeMap<>(); for (Class c : (Class[]) get( DevChest.class, null, "EXCLUSIVE" )) for (com.shatteredpixel.shatteredpixeldungeon.journal.Catalog q : com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.values()) if (q.items().contains( c )) dup.put( c.getSimpleName() + "@" + q, 1 ); ck( dup.isEmpty(), "앞 분류와 겹치는 것 " + dup.keySet() ); log( "POKER 문제 " + a.pBad ); st = 0; a.finishAll(); }
	}
	static void fit( String what ) throws Exception { TreeMap<String, String> bad = new TreeMap<>(); Window w = a.top(); if (w == null){ ck( false, "창 없음 " + what ); return; } float W = (Integer) get( Window.class, w, "width" ), H = (Integer) get( Window.class, w, "height" ); a.fits( w, W, H, what, bad ); ck( bad.isEmpty() && W + 12 <= com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.uiCamera.width + 1 && H + 12 <= com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.uiCamera.height, "창 크기 " + what + " " + W + "x" + H + " " + bad ); }

	// ── 충전의 마법부여(바로 채우기)와 개발자의 마법부여 주문서
	static int num( Object o, Class c, String n ){ try { return ((Number) get( c, o, n )).intValue(); } catch (Exception e){ return -1; } }
	static void charge( Hero h ) throws Exception {
		st++; int k = 0; wait( 900 ); if (st == ++k){ Gdx.graphics.setWindowedMode( 675, 1500 ); wait( 3500 ); a.arena( h ); return; }
		if (st == ++k){ a.clear( h, 0, 0 ); h.lvl = 20; h.STR = 20; h.HT = h.HP = 200; Dungeon.challenges |= Challenges.INVERTED_DUNGEON; t0 = foe( 1, 0, 9000000 ); t0.state = t0.PASSIVE; int bad = 0, n = 0; String odd = ""; TreeMap<String, String> got = new TreeMap<>();
			ArrayList<Class> arts = new ArrayList<>(); for (Class c : Generator.Category.ARTIFACT.classes) arts.add( c ); arts.add( DemonContract.class ); arts.add( GamblerDeck.class ); arts.add( CrimsonGrail.class ); arts.add( ClockworkExoskeleton.class ); arts.add( HolyTome.class ); arts.add( CloakOfShadows.class ); arts.add( CapeOfThorns.class ); arts.add( LloydsBeacon.class ); arts.add( com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal.class ); arts.add( com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing.class );
			for (Class c : arts) for (int mode = 0; mode < 3; mode++) try { Artifact q = (Artifact) Reflection.newInstance( c ); q.identify(); q.cursed = mode == 2; if (mode == 1) q.level( num( q, Artifact.class, "levelCap" ) ); h.belongings.artifact = q; q.activate( h ); set( Artifact.class, q, "charge", 0 ); h.HP = 60; int b0 = h.buffs().size(); boolean re = h.buff( Recharging.class ) != null || h.buff( ArtifactRecharge.class ) != null; for (int i = 0; i < 300; i++) Energizing.charge( h, 1 ); int ch = num( q, Artifact.class, "charge" ), cap = num( q, Artifact.class, "chargeCap" ); n++;
				if (h.buff( Recharging.class ) != null || h.buff( ArtifactRecharge.class ) != null) odd += " 버프남음:" + c.getSimpleName(); if (cap > 0 && ch > cap && !(q instanceof EtherealChains)) odd += " 넘침:" + c.getSimpleName() + ch + "/" + cap; if (mode == 2 && ch > 0) odd += " 저주인데 참:" + c.getSimpleName() + ch; if (h.HP > h.HT) odd += " 체력넘침:" + c.getSimpleName(); got.put( c.getSimpleName() + (mode == 1 ? "+" : mode == 2 ? "!" : ""), ch + "/" + cap ); for (Buff b : h.buffs().toArray( new Buff[0] )) if (b instanceof Artifact.ArtifactBuff) b.detach(); h.belongings.artifact = null; } catch (Throwable e){ bad++; odd += " 오류:" + c.getSimpleName() + mode + " " + e + " " + (e.getStackTrace().length > 0 ? e.getStackTrace()[0] : ""); h.belongings.artifact = null; }
			ck( bad == 0 && odd.isEmpty(), "유물 " + arts.size() + "가지 x3 (+0·최대·저주) 바로 채우기" + odd ); log( "CHARGE " + got );
			odd = ""; int wn = 0; for (Class c : new Class[]{ com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfEarthCore.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfWarding.class }) try { com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand w = (com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand) Reflection.newInstance( c ); w.identify(); w.level( 5 ); w.collect(); int max = w.maxCharges; w.curCharges = 0; int at1 = -1; for (int i = 1; i <= 100; i++){ Energizing.charge( h, 1 ); if (at1 < 0 && w.curCharges == 1) at1 = i; } if (w.curCharges != max || at1 != 4) odd += " " + c.getSimpleName() + " " + w.curCharges + "/" + max + " 첫 충전 " + at1; wn++; w.detachAll( h.belongings.backpack ); } catch (Throwable e){ odd += " 오류 " + c.getSimpleName() + e + e.getStackTrace()[0]; } ck( odd.isEmpty(), "막대 " + wn + "가지: 네 번 발동에 충전량 1, 넘치지 않음" + odd );
			Buff.affect( h, MagicImmune.class, 5f ); com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand w = new com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFrost(); w.identify(); w.collect(); w.curCharges = 0; for (int i = 0; i < 40; i++) Energizing.charge( h, 1 ); int im = w.curCharges; h.buff( MagicImmune.class ).detach(); for (int i = 0; i < 40; i++) Energizing.charge( t0, 1 ); int fo = w.curCharges; ck( im == 0 && fo == 0, "마법 면역 중·적이 든 무기로는 차지 않음 " + im + " " + fo );
			//진짜로 때려서: 무기 종류마다, 마법부여마다
			int errs = 0, tot = 0; String er = ""; ArrayList<Class> es = new ArrayList<>(); for (Class[] g : new Class[][]{ (Class[]) Weapon.Enchantment.common, (Class[]) Weapon.Enchantment.uncommon, (Class[]) Weapon.Enchantment.rare, (Class[]) Weapon.Enchantment.curses }) es.addAll( Arrays.asList( g ) ); t0.sprite.visible = false; h.belongings.artifact = new HornOfPlenty(); h.belongings.artifact.identify(); h.belongings.artifact.activate( h ); Ring rf = new RingOfFocus(); rf.identify(); rf.level( 3 ); h.belongings.ring = rf; rf.activate( h );
			for (Class e : es) for (Weapon q : new Weapon[]{ new Longsword(), new Dagger(), new Dart(), new com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow(), new ThrowingKnife() }) for (int i = 0; i < 40; i++) try { q.identify(); q.level( 4 ); q.enchantment = (Weapon.Enchantment) Reflection.newInstance( e ); if (e.getSimpleName().matches( "Displacing|Explosive|Wayward|Wondrous|Sacrificial|Elastic" )) continue; h.HP = h.HT; h.belongings.weapon = q; tot++; q.proc( h, t0, 20 ); com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfFocus.onHit( h, t0 ); } catch (Throwable x){ errs++; if (er.length() < 400) er += " " + e.getSimpleName() + "+" + q.getClass().getSimpleName() + " " + x + (x.getStackTrace().length > 0 ? x.getStackTrace()[0] : ""); } ck( errs == 0, "마법부여 " + es.size() + "가지를 무기 다섯으로 " + tot + "번" + er ); t0.sprite.visible = true;
			a.clear( h, 0, 0 ); h.belongings.weapon = null; if (h.buff( Burning.class ) != null) h.buff( Burning.class ).detach(); new DevEnchanter().collect(); Longsword v = new Longsword(); v.identify(); v.collect(); up = v; com.shatteredpixel.shatteredpixeldungeon.items.armor.PlateArmor pa = new com.shatteredpixel.shatteredpixeldungeon.items.armor.PlateArmor(); pa.identify(); pa.collect(); return; }
		if (st == ++k){ a.closeAll(); h.belongings.getItem( DevEnchanter.class ).execute( h, "READ" ); wait( 1200 ); return; }
		if (st == ++k){ a.shot( "bag", 1 ); a.closeAll(); GameScene.show( new WndDevEnchant( up ) ); return; }
		if (st == ++k){ a.shot( "list", 1 ); fit( "부여 목록" ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane p = null; for (Object g : (ArrayList) get( com.watabou.noosa.Group.class, a.top(), "members" )) if (g instanceof com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane) p = (com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane) g; ArrayList it = (ArrayList) get( com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane.class, p, "items" ); ck( it.size() == Weapon.Enchantment.common.length + Weapon.Enchantment.uncommon.length + Weapon.Enchantment.rare.length + Weapon.Enchantment.curses.length + 4, "무기 마법 " + it.size() + "줄(제목 넷 포함)" ); com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane.ListItem r = (com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane.ListItem) it.get( 3 ); ck( r.onClick( r.left() + 5, r.top() + 5 ), "줄을 누름" ); return; }
		if (st == ++k){ a.shot( "ask", 1 ); fit( "부여 확인" ); a.opt( 0 ); wait( 1500 ); return; }
		if (st == ++k){ a.shot( "applied", 1 ); Weapon v = (Weapon) up; ck( v.enchantment != null && v.enchantment.getClass() == Weapon.Enchantment.common[2] && !v.cursed && a.top() == null, "고른 마법이 부여됨 " + v.name() ); int ok = 0, all = 0; for (Class[] g : new Class[][]{ (Class[]) Weapon.Enchantment.common, (Class[]) Weapon.Enchantment.uncommon, (Class[]) Weapon.Enchantment.rare, (Class[]) Weapon.Enchantment.curses }) for (Class c : g){ all++; DevEnchanter.apply( v, Reflection.newInstance( c ) ); if (v.enchantment.getClass() == c && v.cursed == v.enchantment.curse() && !v.name().contains( "!!!" )) ok++; }
			com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor q = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.armor.PlateArmor.class ); for (Class[] g : new Class[][]{ (Class[]) com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor.Glyph.common, (Class[]) com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor.Glyph.uncommon, (Class[]) com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor.Glyph.rare, (Class[]) com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor.Glyph.curses }) for (Class c : g){ all++; DevEnchanter.apply( q, Reflection.newInstance( c ) ); if (q.glyph.getClass() == c && q.cursed == q.glyph.curse()) ok++; } DevEnchanter.apply( v, null ); DevEnchanter.apply( q, null ); ck( ok == all && v.enchantment == null && q.glyph == null && !v.cursed, "마법 " + ok + "/" + all + " 부여, 지우기" ); GameScene.show( new WndDevEnchant( q ) ); return; }
		if (st == ++k){ a.shot( "armor", 1 ); fit( "갑옷 목록" ); a.closeAll(); DevChest c = new DevChest(); c.execute( h, "OPEN" ); Class W = DevChest.WndDevChest.class; int i = 0, sc = -1; for (Object x : (ArrayList) get( W, a.top(), "cats" )){ Object cat = null; Field f = x.getClass().getDeclaredField( "cat" ); f.setAccessible( true ); if (f.get( x ) == com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.SCROLLS) sc = i; i++; } a.closeAll(); set( W, null, "catIdx", sc ); set( W, null, "page", 0 ); c.execute( h, "OPEN" ); return; }
		if (st == ++k){ a.shot( "chest", 1 ); a.closeAll(); log( "CHARGE 끝" ); a.finishAll(); }
	}

	// ── 거대한 도서관 (12-29)
	static void libgen( Hero h ) throws Exception {
		st++; wait( 900 ); int k = 0;
		if (st == ++k){ Gdx.graphics.setWindowedMode( 2000, 900 ); wait( 3500 ); h.lvl = 25; h.HT = h.HP = AutoPlay.GOD; return; }
		if (st == ++k){
			Level keep = Dungeon.level; Object live = Game.scene(); AutoPlay.scene( null ); TreeMap<String, Integer> bad = new TreeMap<>(), mobs = new TreeMap<>(), rooms = new TreeMap<>(); int d0 = Dungeon.depth, c0 = Dungeon.challenges, hp0 = h.pos; long sd = Dungeon.seed; Routes.halls = Routes.Halls.GREAT_LIBRARY;
			TreeMap<String, Integer> base = new TreeMap<>(); for (int D = 20; D <= 25; D++){ int d = D; boolean plain = D == 20; if (plain){ Routes.halls = Routes.Halls.DEMON_HALLS; d = 22; } else Routes.halls = Routes.Halls.GREAT_LIBRARY; int n = d == 25 ? 5 : 40, shelf = 0, floor = 0, sign = 0, lamp = 0, pile = 0, ladder = 0, tend = 0, mob = 0, cells = 0, dist = 0;
				for (int r = 0; r < n; r++){ Dungeon.depth = d; Dungeon.seed = 5100 + r * 17 + d; Dungeon.level = null; h.pos = 0; SpecialReset(); Level l; try { l = Dungeon.newLevel(); } catch (Throwable e){ add( bad, d + " 만들기 " + e + " " + e.getStackTrace()[0] ); continue; } Dungeon.level = l; int w = l.width();
					if (!plain && !(l instanceof FireBan)) add( bad, d + " 다른 층 " + l.getClass().getSimpleName() );
					boolean[] ok = new boolean[l.length()]; for (int i = 0; i < ok.length; i++){ int t = l.map[i]; ok[i] = l.passable[i] || (l.avoid[i] && !l.solid[i] && !l.pit[i]) || t == Terrain.DOOR || t == Terrain.SECRET_DOOR || t == Terrain.LOCKED_DOOR || t == Terrain.CRYSTAL_DOOR || t == Terrain.BARRICADE || l.traps.get( i ) != null; if (t == Terrain.BOOKSHELF) shelf++; if (l.passable[i]) floor++; if (!plain && l.flamable[i] && t != Terrain.BARRICADE) add( bad, d + " 불에 타는 칸 " + t ); }
					PathFinder.setMapSize( w, l.height() ); PathFinder.buildDistanceMap( l.entrance(), ok ); LevelTransition out = l.getTransition( LevelTransition.Type.REGULAR_EXIT ); if (out == null){ if (d < 25) add( bad, d + " 출구 없음" ); } else if (PathFinder.distance[out.cell()] == Integer.MAX_VALUE) add( bad, d + " 출구에 못 감" ); else dist += PathFinder.distance[out.cell()];
					int cut = 0; for (int i = 0; i < ok.length; i++) if (l.passable[i] && PathFinder.distance[i] == Integer.MAX_VALUE) cut++; if (cut > 0 && d < 25) add( bad, d + " 끊긴 바닥 씨앗 " + Dungeon.seed + " 칸 " + cut + " 느낌 " + l.feeling ); for (Heap p : l.heaps.valueList()){ if (PathFinder.distance[p.pos] == Integer.MAX_VALUE) add( bad, d + " 못 가는 물건 " + p.peek().getClass().getSimpleName() ); if (l.solid[p.pos]) add( bad, d + " 책장 속 물건" ); }
					int[] ps = plain ? new int[0] : l instanceof LibraryLevel ? ((LibraryLevel) l).props : ((LibraryBossLevel) l).props(); int sg = 0; for (int i = 0; i < ps.length; i++){ if (ps[i] == 0) lamp++; if (ps[i] == 1){ sg++; sign++; } if (ps[i] == 2) ladder++; if (ps[i] >= 3 && ps[i] <= 6) tend++; if (ps[i] == 7) pile++; } if (sg != 1 && !plain) add( bad, d + " 팻말 " + sg + "개" );
					for (Trap t : l.traps.valueList()) if (t.getClass().getSimpleName().matches( "BlazingTrap|BurningTrap" )) add( bad, d + " 불 함정" ); for (Blob b : l.blobs.values()) if (b instanceof Fire || b.getClass().getSimpleName().equals( "EternalFire" )) add( bad, d + " 불 방" );
					for (Mob m : l.mobs){ mob++; Integer q = mobs.get( m.getClass().getSimpleName() ); mobs.put( m.getClass().getSimpleName(), q == null ? 1 : q + 1 ); if (l.solid[m.pos]) add( bad, d + " 책장 속 몹 " + m.getClass().getSimpleName() ); } if (l instanceof RegularLevel) for (Room x : ((RegularLevel) l).rooms()) add( rooms, x.getClass().getSimpleName() ); cells += l.length(); }
				if (plain){ int c = 0; for (String q : bad.keySet()) if (q.contains( "끊긴" )) c++; int it = 0; for (Map.Entry<String, Integer> e : bad.entrySet()) if (e.getKey().contains( "못 가는" )) it += e.getValue(); log( "LIB 원작 지옥 22층 40판 끊긴 판 " + c + " 못 가는 물건 " + it ); bad.clear(); mobs.clear(); rooms.clear(); continue; } int c9 = 0, i9 = 0; for (Map.Entry<String, Integer> e : bad.entrySet()){ if (e.getKey().startsWith( d + " 끊긴" )) c9++; if (e.getKey().startsWith( d + " 못 가는" )) i9 += e.getValue(); } for (String q : bad.keySet().toArray( new String[0] )) if (q.startsWith( d + " 끊긴" ) || q.startsWith( d + " 못 가는" )) bad.remove( q ); log( "LIB " + d + " 끊긴 판 " + c9 + " 못 가는 물건 " + i9 );
				log( "LIB " + d + "층 " + n + "판: 책장 " + shelf / n + " 바닥 " + floor / n + " 등 " + lamp / n + " 팻말 " + sign + " 사다리 " + ladder / n + " 책 더미 " + pile / n + " 자국 " + tend / n + " 몹 " + r1( mob / (float) n ) + " 넓이 " + cells / n + " 출구까지 " + dist / n ); }
			for (Map.Entry<String, Integer> e : bad.entrySet()) log( "문제 " + e.getValue() + "번 " + e.getKey() ); ck( bad.isEmpty(), "도서관 층 만들기 문제 갈래 " + bad.size() ); log( "LIB 몹 " + mobs ); log( "LIB 방 " + rooms );
			String no = ""; for (int d = 21; d <= 25; d += 4){ Dungeon.depth = d; Level l = Dungeon.newLevel(); Dungeon.level = l; for (int t = 0; t < 40; t++) try { if (l.tileName( t ).equals( Messages.NO_TEXT_FOUND ) && t < 35 || l.tileDesc( t ).equals( Messages.NO_TEXT_FOUND )) no += " " + d + ":" + t; } catch (Throwable e){ no += " " + d + ":" + t + e; } if (Messages.get( l, "entry" ).contains( "!!!" )) no += " entry"; }
			for (String q : new String[]{ "sign", "lamp", "ladder", "tendril", "pile" }) if (Messages.get( LibraryLevel.class, q + "_name" ).contains( "!!!" ) || Messages.get( LibraryLevel.class, q + "_desc" ).contains( "!!!" )) no += " " + q; ck( no.isEmpty(), "지형 글" + no ); log( "LIB 갈림길 " + Routes.Halls.GREAT_LIBRARY.title() + ": " + Routes.Halls.GREAT_LIBRARY.desc().replace( '\n', ' ' ) );
			int[] ch = new int[6]; Dungeon.depth = 22; Dungeon.level = Dungeon.newLevel(); Dungeon.challenges = Challenges.CHAMPION_ENEMIES; int bl = 0, all = 0; for (int i = 0; i < 3000; i++){ Dungeon.mobsToChampion = 1; Mob m = new LibraryMobs.Scribe(); ChampionEnemy.rollForChampion( m ); for (Buff b : m.buffs()) if (b instanceof ChampionEnemy){ all++; if (b instanceof ChampionEnemy.Blazing) bl++; } } ck( bl == 0 && all > 2900, "강화 개체 " + all + " 가운데 불타는 " + bl );
			Dungeon.challenges = c0; Dungeon.depth = d0; Dungeon.seed = sd; Dungeon.level = keep; h.pos = hp0; PathFinder.setMapSize( keep.width(), keep.height() ); AutoPlay.scene( live ); Actor.clear(); log( "LIBGEN 끝" ); a.finishAll(); return; } }
	static void libshow( Hero h ) throws Exception {
		st++; wait( 900 ); int k = 0; if (st == ++k){ Gdx.graphics.setWindowedMode( 2000, 900 ); wait( 3500 ); h.lvl = 25; h.HT = h.HP = AutoPlay.GOD; Routes.halls = Routes.Halls.GREAT_LIBRARY; return; }
		if (st == ++k){ a.riGo( 21, 9021 ); return; }
		int stop = st - 3; int fl = stop / 7, q = stop % 7; if (fl >= 4){ log( "LIBSHOW 끝" ); a.finishAll(); return; } Level l = Dungeon.level; h.HP = h.HT = AutoPlay.GOD;
		if (q == 0){ log( "LIB 도착 " + Dungeon.depth + " " + l.getClass().getSimpleName() + " 보이는 거리 " + l.viewDistance + " 창 " + a.top() ); for (Mob m : l.mobs) m.state = m.PASSIVE; a.shot( "arrive" + Dungeon.depth, 1 ); return; }
		if (q < 6){ ArrayList<Room> rs = new ArrayList<>(); for (Room x : ((RegularLevel) l).rooms()) if (x.width() >= 7 && x.height() >= 6) rs.add( x ); Room x = rs.get( (q * 5 + fl) % rs.size() ); int c = -1; for (int t = 0; t < 200 && c == -1; t++){ int z = l.pointToCell( x.random( 2 ) ); if (l.passable[z] && Actor.findChar( z ) == null) c = z; } if (c != -1){ a.warp( h, l, c ); a.closeAll(); for (Mob m : l.mobs) m.state = m.PASSIVE; sub = 1; }
			log( "LIB 방 " + x.getClass().getSimpleName() + " " + x.width() + "x" + x.height() ); final String tag = "f" + Dungeon.depth + "_" + q + "_" + x.getClass().getSimpleName(); later( tag, 700 ); wait( 1400 ); return; }
		if (fl < 3) a.riGo( 22 + fl, 9022 + fl ); }

	static Mob lm;
	static final Class[] LM = { LibraryMobs.Librarian.class, LibraryMobs.Grimoire.class, LibraryMobs.Scribe.class, LibraryMobs.Bookworm.class, LibraryMobs.WormNest.class, LibraryMobs.WalkingShelf.class, LibraryMobs.Gale.class, LibraryMobs.Boulder.class, LibraryMobs.Bolt.class };
	static void libmob( Hero h ) throws Exception {
		st++; wait( 500 ); int k = 0; Level l = Dungeon.level; if (h.HP < AutoPlay.GOD && h.HT == AutoPlay.GOD) dmgs += AutoPlay.GOD - h.HP; h.HP = h.HT = AutoPlay.GOD; if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 );
		if (st == ++k){ Gdx.graphics.setWindowedMode( 1200, 900 ); wait( 3500 ); h.lvl = 25; Routes.halls = Routes.Halls.GREAT_LIBRARY; return; }
		if (st == ++k){ a.riGo( 22, 9100 ); return; }
		if (st == ++k){ ck( l instanceof LibraryLevel, "도서관 " + l.getClass().getSimpleName() ); for (Mob m : l.mobs.toArray( new Mob[0] )){ m.destroy(); m.sprite.killAndErase(); }
			//가장 넓은 방 가운데를 싸움터로
			Room best = null; for (Room x : ((RegularLevel) l).rooms()) if (best == null || x.width() * x.height() > best.width() * best.height()) best = x; for (int y = best.top + 1; y < best.bottom; y++) for (int x = best.left + 1; x < best.right; x++){ int c = x + y * l.width(); l.traps.remove( c ); Level.set( c, y == best.top + 1 ? Terrain.BOOKSHELF : Terrain.EMPTY_SP ); GameScene.updateMap( c ); }
			a.warp( h, l, l.pointToCell( best.center() ) ); a.closeAll(); Dungeon.observe();
			//화기엄금
			h.belongings.weapon = null; for (int i = 0; i < 6; i++) new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage().collect(); int c = h.pos + 2; Heap p = l.drop( new com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage(), c ); p.burn(); boolean scroll = l.heaps.get( c ) != null; int sh = 0, s0 = 0; for (int i = 0; i < l.length(); i++) if (l.map[i] == Terrain.BOOKSHELF) s0++;
			for (int i = best.left + 1; i < best.right; i++) GameScene.add( Blob.seed( i + (best.top + 2) * l.width(), 8, Fire.class ) ); Blob f = l.blobs.get( Fire.class ); int turns = 0; for (int i = 0; i < 14 && f != null && f.volume > 0; i++){ f.act(); turns++; } for (int i = 0; i < l.length(); i++) if (l.map[i] == Terrain.BOOKSHELF) sh++; if (f != null) f.fullyClear();
			Burning b = Buff.affect( h, Burning.class ); int n0 = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage.class ).quantity(); for (int i = 0; i < 60; i++){ b.reignite( h ); b.act(); } int n1 = h.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage.class ).quantity(); b.detach(); ck( scroll && sh == s0 && n1 == n0, "화기엄금: 바닥 주문서 " + scroll + " 책장 " + s0 + "→" + sh + "(" + turns + "턴) 가방 주문서 " + n0 + "→" + n1 ); wait( 1500 ); return; }
		int i = (st - 4) / 26, q = (st - 4) % 26; if (i >= LM.length){ log( "LIBMOB 끝" ); a.finishAll(); return; }
		if (q == 0){ for (Mob m : l.mobs.toArray( new Mob[0] )){ m.destroy(); if (m.sprite != null) m.sprite.killAndErase(); } bare( h ); h.buffs(); lm = (Mob) Reflection.newInstance( LM[i] ); lm.pos = h.pos + 4 - l.width(); lm.state = lm instanceof DemonSpawner ? lm.PASSIVE : lm.HUNTING; GameScene.add( lm ); if (!(lm instanceof DemonSpawner)) lm.aggro( h ); lastH = h.HP; got.clear(); dmgs = 0;
			ck( !lm.name().contains( "!!!" ) && !lm.description().contains( "!!!" ), lm.name() + " 체력 " + lm.HT + " " + lm.info().replace( '\n', ' ' ) ); later( "m" + i + "_" + LM[i].getSimpleName(), 250 ); return; }
		for (Buff b : h.buffs()) if (b.type == Buff.buffType.NEGATIVE) got.add( b.getClass().getSimpleName() ); if (q == 3 || q == 8 || q == 13) later( "m" + i + "_" + LM[i].getSimpleName() + "_" + q, 120 );
		if (q == 24){ int worms = 0; for (Mob m : l.mobs) if (m instanceof LibraryMobs.Bookworm) worms++; log( "LIB 몹 " + LM[i].getSimpleName() + " 준 피해 " + dmgs + " 걸린 것 " + got + " 책벌레 " + worms ); lm.damage( 9999, h ); lm.damage( 9999, h ); later( "m" + i + "_" + LM[i].getSimpleName() + "_die", 180 ); wait( 1200 ); return; }
		if (q == 25) return; HashSet<Integer> dg = a.danger(); if (dg.contains( h.pos )) for (int n : PathFinder.NEIGHBOURS8) if (l.passable[h.pos + n] && !dg.contains( h.pos + n ) && Actor.findChar( h.pos + n ) == null && q % 2 == 0){ a.go( h, h.pos + n ); return; } h.rest( false ); wait( 220 ); }
	static int lastH, dmgs; static TreeSet<String> got = new TreeSet<>();

	static int lbN, lbTaken, lbMax, lbTrap, lbDodge, lbLast, lbSlides, lbCut, lbSaved; static TreeMap<String, Integer> lbUsed = new TreeMap<>(); static TreeMap<String, Integer> lbHit = new TreeMap<>(); static int[] lbRows; static boolean lbShot, lbPend; static String lbMove = "";
	static HeadLibrarian keeper(){ for (Mob m : Dungeon.level.mobs) if (m instanceof HeadLibrarian) return (HeadLibrarian) m; return null; }
	static int open( LibraryBossLevel l, Hero h ){ int n = 0, r = 0; PathFinder.buildDistanceMap( h.pos, l.passable ); for (int i = 0; i < l.length(); i++) if (l.inArena( i ) && l.passable[i]){ n++; if (PathFinder.distance[i] < Integer.MAX_VALUE) r++; } return n - r; }
	static void libboss( Hero h, AutoPlay.Sc s ) throws Exception {
		st++; Level l0 = Dungeon.level; int k = 0; wait( 900 ); if (h.buff( Hunger.class ) != null) h.buff( Hunger.class ).satisfy( 100 ); int which = s.name.charAt( 11 ) - '0';
		if (st == ++k){ Gdx.graphics.setWindowedMode( which % 2 == 0 ? 675 : 2000, which % 2 == 0 ? 1500 : 900 ); wait( 4000 ); h.lvl = 27; h.updateHT( true ); h.HT = h.HP = AutoPlay.GOD; Greatsword g = new Greatsword(); g.level( 7 ); g.identify(); h.belongings.weapon = g; h.STR = 20; Routes.halls = Routes.Halls.GREAT_LIBRARY; if (s.strong) Dungeon.challenges |= Challenges.STRONGER_BOSSES; return; }
		if (st == ++k){ a.riGo( 25, 9200 + which ); return; }
		if (st == ++k){ if (!(l0 instanceof LibraryBossLevel)){ ck( false, "대서고가 아님 " + l0.getClass().getSimpleName() ); a.finishAll(); return; } a.shot( "arrive", 1 ); HeadLibrarian b = keeper(); ck( b != null && b.HT == (s.strong ? 1250 : 1000), "도서관장 " + b.name() + " 체력 " + b.HT + " " + b.description().replace( '\n', ' ' ) ); int bad = 0; for (int i = 0; i < 3; i++) for (int c : LibraryBossLevel.layoutCells( i )) if (!((LibraryBossLevel) l0).inArena( c ) || c == LibraryBossLevel.CENTER) bad++; ck( bad == 0, "서가 배치 벗어난 칸 " + bad ); return; }
		if (st == ++k){ a.put( h, 15, 20 ); Dungeon.level.occupyCell( h ); a.film( "wake", 6 ); wait( 2500 ); lbN = lbTaken = lbMax = lbTrap = lbDodge = lbSlides = lbCut = lbSaved = 0; lbLast = -1; lbUsed.clear(); lbHit.clear(); lbShot = false; return; }
		LibraryBossLevel l = (LibraryBossLevel) l0; HeadLibrarian b = keeper(); if (st == ++k){ a.live = 0; ck( l.locked && l.map[15 + 22 * 31] == Terrain.BOOKSHELF, "입구가 서가로 막힘 " + l.locked ); a.shot( "sealed", 1 ); return; }
		if (b == null || sub == 9){ if (sub != 9){ sub = 9; st = 100; ck( !l.locked && l.map[15 + 22 * 31] != Terrain.BOOKSHELF && l.map[l.exit()] == Terrain.EXIT, "이김: 입구 열림 " + !l.locked + " 계단 " + (l.map[l.exit()] == Terrain.EXIT) ); PathFinder.buildDistanceMap( h.pos, l.passable ); String it = ""; for (Heap p : l.heaps.valueList()) for (Item i : p.items) it += " " + i.getClass().getSimpleName(); ck( PathFinder.distance[l.exit()] < 99 && it.contains( "Amulet" ), "계단까지 " + PathFinder.distance[l.exit()] + " 떨어진 것" + it ); int left = 0; for (Mob m : l.mobs) if (m instanceof LibraryMobs.Primal) left++; ck( left == 0, "남은 정령 " + left );
				log( "LIBBOSS " + s.name + " " + lbN + "턴 받은 피해 " + lbTaken + " 가장 큰 " + lbMax + " 갇힘 " + lbTrap + " 피함 " + lbDodge + " 기술 " + lbUsed + " 맞은 기술 " + lbHit + " 서가 움직임 " + lbSlides + " 끊긴 적 " + lbCut ); wait( 2500 ); return; }
			if (st == 101){ a.shot( "won", 1 ); a.closeAll(); return; } sub = 0; log( "LIBBOSS 끝" ); a.finishAll(); return; }
		if (a.top() != null) a.closeAll(); lbN++; a.slow = 0.5f; wait( 60 ); String[] K = { "서가", "광선", "폭발", "잉크", "소환", "문양", "재배열" }; int aimed = (Integer) get( HeadLibrarian.class, b, "aimed" ); boolean pend = ChampionStrike.pending( b );
		if (h.HP < AutoPlay.GOD && lbLast > 0){ int d = AutoPlay.GOD - h.HP; lbTaken += d; lbMax = Math.max( lbMax, d ); add( lbHit, lbMove ); boolean near = false; for (Mob m : l.mobs) if (l.distance( m.pos, h.pos ) <= 1) near = true; if (!near) add( lbHit, "멀리서 " + lbMove + d ); } h.HT = h.HP = lbLast = AutoPlay.GOD; if (pend && aimed >= 0) lbMove = K[aimed]; else if (!pend) lbMove = "평타·정령";
		int[] rows = (int[]) get( LibraryBossLevel.class, l, "rows" ); if (lbRows != null && !Arrays.equals( rows, lbRows )){ lbSlides++; int c = open( l, h ); if (c > 0){ lbCut++; log( "문제 끊긴 바닥 " + c + " 줄 " + Arrays.toString( rows ) ); } if (lbSlides <= 3) a.shot( "slid", 3 ); } lbRows = rows.clone(); if (l.solid[h.pos] || l.solid[b.pos]) log( "문제 책장 속 " + l.solid[h.pos] + l.solid[b.pos] ); for (Mob m : l.mobs) if (l.solid[m.pos]) log( "문제 책장 속 " + m.name() );
		if (pend && !lbPend && aimed >= 0){ String key = K[aimed]; add( lbUsed, key ); if (lbUsed.get( key ) <= 2){ a.shot( "aim" + aimed, 2 ); if (lbUsed.get( key ) == 1) a.film( "hit" + aimed, 8 ); } } lbPend = pend;
		if (lbN == 40 && lbSaved == 0){ lbSaved = b.HP; int ph = b.phase(); a.reload(); return; } if (lbN == 41 && lbSaved > 0) ck( b.HP == lbSaved && b.phase() >= 0, "이어 하기 체력 " + lbSaved + "→" + b.HP + " 국면 " + b.phase() + " 잠김 " + l.locked ); if (lbN == 41){ l.locked = true; }
		if (lbN % 60 == 0) log( "LIBBOSS t" + lbN + " 국면 " + b.phase() + " 체력 " + b.HP + " 받은 피해 " + lbTaken + " 갇힘 " + lbTrap + " 기술 " + lbUsed );
		int limit = which < 2 ? 150 : 90; if (b.phase() == 0 && lbN > limit) b.damage( 400, h ); else if (b.phase() == 1 && lbN > limit * 2) b.damage( 400, h ); else if (b.phase() == 2 && lbN > limit * 3){ a.film( "die", 10 ); b.damage( 2000, h ); b.damage( 2000, h ); h.rest( false ); wait( 3500 ); return; }
		int floor = b.phase() == 0 ? b.HT * 2 / 3 + 60 : b.phase() == 1 ? b.HT / 3 + 60 : 80; if (b.HP < floor + 80 && !(Boolean) get( HeadLibrarian.class, b, "shift" )) b.HP = floor + 200;
		int to = a.flee( h ); if (to == -2){ lbTrap++; log( "문제 갇힘 t" + lbN + " " + lbMove + " 속박 " + (h.buff( Roots.class ) != null) + " 마비 " + h.paralysed + " 느림 " + (h.buff( Cripple.class ) != null) + " 국면 " + b.phase() ); a.shot( "trapped", 4 ); h.rest( false ); return; } if (to == -3){ h.rest( false ); return; } if (to != -1){ if (Actor.findChar( to ) == null) lbDodge++; a.go( h, to ); return; }
		Mob t = b; for (Mob m : l.mobs) if (m instanceof LibraryMobs.Primal && l.distance( m.pos, h.pos ) < l.distance( t.pos, h.pos )) t = m; if (lbN % 4 == 0 && l.distance( h.pos, t.pos ) > 1) h.rest( false ); else if (l.distance( h.pos, t.pos ) <= 1) a.go( h, t.pos ); else { PathFinder.buildDistanceMap( t.pos, l.passable ); int bc = -1; for (int n : PathFinder.NEIGHBOURS8){ int c = h.pos + n; if (l.passable[c] && Actor.findChar( c ) == null && PathFinder.distance[c] < Integer.MAX_VALUE && (bc == -1 || PathFinder.distance[c] < PathFinder.distance[bc])) bc = c; } if (bc == -1) h.rest( false ); else a.go( h, bc ); }
	}
}
