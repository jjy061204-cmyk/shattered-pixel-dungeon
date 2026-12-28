package com.shatteredpixel.shatteredpixeldungeon;

import com.shatteredpixel.shatteredpixeldungeon.actors.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.*;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.*;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.*;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.levels.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.scenes.*;
import com.shatteredpixel.shatteredpixeldungeon.ui.*;
import com.shatteredpixel.shatteredpixeldungeon.windows.*;
import com.watabou.noosa.Game;
import com.watabou.utils.*;
import java.io.*;
import java.lang.reflect.Field;
import java.util.*;

//겹쳐 쓰기 점검 (Fuzz를 물려받음)
//  mix:<직업>:<조각>   아이템·기술·버프를 둘 셋씩 골라 같은 턴이나 이어진 턴에 겹쳐 쓰고, 남은 자국(마비·투명·부유 셈, 화면 밖 몹, 멈춘 시간, 지나친 배율)을 봄
//  pick:<직업>:<조각>  무언가를 고르게 하는 아이템(강화·변환·재활용·판매…)마다 모든 아이템을 골라 봄 — 하나뿐인 아이템이 사라지는지
//  brew:<조각>/<전체>  재료 하나·둘은 모두, 셋은 아무렇게나 넣어 솥을 끓여 봄 — 튕김, 하나뿐인 아이템, 에너지가 불어나는 고리
//  stack:<직업>:<조각> 강해지는 것 하나하나의 배율을 재고, 둘씩·모두 겹쳤을 때의 배율을 적음
public class Mix extends Fuzz {

	static final HashSet<String> MODS = new HashSet<>();   //모드가 더한 클래스 (runfz.sh가 원작 4.0.2와 견주어 적음)
	static { try { BufferedReader r = new BufferedReader( new FileReader( "fzlib/fz_mods.txt" ) ); String l; while ((l = r.readLine()) != null) MODS.add( l.trim() ); r.close(); } catch (Throwable t){ System.out.println( "AP 모드 목록 없음 " + t ); } }
	static boolean mod( Class c ){ String n = c.getName(); int i = n.indexOf( '$' ); return MODS.contains( i < 0 ? n : n.substring( 0, i ) ); }
	ArrayList<Class> mine = new ArrayList<>(), base = new ArrayList<>();
	void split(){ if (!mine.isEmpty()) return; for (Iterator<Class> q = items.iterator(); q.hasNext(); ) if (q.next().getName().endsWith( "Plant$Seed" )) q.remove(); for (Class c : items) (mod( c ) ? mine : base).add( c ); log( "모드 아이템 " + mine.size() + " 원작 " + base.size() ); }
	Class pickItem( int modPct ){ return any( chance( modPct ) ? mine : base ); }

	@Override boolean extra( Hero h ) throws Exception {
		if (!mode.matches( "mix|pick|stack|brew" )) return false; split(); checks( h );
		if (mode.equals( "mix" )) mixStep( h ); else if (mode.equals( "pick" )) pickStep( h ); else if (mode.equals( "brew" )) brewStep( h ); else stackStep( h ); return true; }

	// ── 늘 맞아야 하는 것: 겹쳤다 풀린 자국
	HashMap<String, Integer> odd = new HashMap<>(); int chk = 0; float now0 = -1; int act0 = 0; int gold0 = -1;
	void suspect( HashMap<String, Integer> cur, String key, String more ){ int n = odd.containsKey( key ) ? odd.get( key ) + 1 : 1; cur.put( key, n ); if (n == 4) bug( "자국", key, new Diff( more ) ); }
	String buffs( Char c ){ StringBuilder b = new StringBuilder(); for (Buff q : c.buffs()) b.append( " " ).append( sname( q ) ); return b.toString(); }
	void checks( Hero h ){
		if (++chk % 3 != 0) return; HashMap<String, Integer> cur = new HashMap<>(); Level l = Dungeon.level;
		ArrayList<Char> all = new ArrayList<>(); all.add( h ); for (Mob m : l.mobs.toArray( new Mob[0] )) all.add( m );
		Collection<Actor> act = new HashSet<>( Actor.all() );
		for (Char c : all){ if (c == null || !c.isAlive()) continue; String n = c == h ? "영웅" : sname( c ); int pa = 0, inv = 0; boolean root = false, fly = false;
			for (Buff b : c.buffs()){ if (b.target != c) suspect( cur, n + " 버프의 주인이 다름 " + sname( b ), "" ); if (!act.contains( b )) suspect( cur, n + " 차례를 받지 못하는 버프 " + sname( b ), buffs( c ) );
				String q = sname( b ); if (b instanceof Paralysis || b instanceof Frost || b instanceof MagicalSleep || b instanceof TimeStasis || q.endsWith( "$timeStasis" ) || q.equals( "MageArts$Bubble" ) || q.startsWith( "StoppedPlace$" )) pa++; if (b instanceof Invisibility || b instanceof TimeStasis || q.endsWith( "$timeStasis" ) || q.endsWith( "$cloakStealth" )) inv++; if (b instanceof Roots) root = true; if (b instanceof Levitation || b instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.Riding && ((com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.Riding) b).flies()) fly = true;
				float cd = b.cooldown(); if (Float.isNaN( cd ) || Float.isInfinite( cd )) suspect( cur, n + " 버프의 시간이 셀 수 없음 " + q, "" ); else if (b instanceof FlavourBuff && cd > 3000 && !q.equals( "MirrorImage$MirrorInvis" )) suspect( cur, n + " 끝나지 않는 버프 " + q, "" + cd ); }
			if (c.paralysed != pa && !(c instanceof RedDragon)) suspect( cur, n + " 마비 셈 " + (c.paralysed > pa ? "남음" : "모자람"), c.paralysed + " / 버프 " + pa + buffs( c ) ); if (c.invisible != inv) suspect( cur, n + " 투명 셈 " + (c.invisible > inv ? "남음" : "모자람"), c.invisible + " / 버프 " + inv + buffs( c ) );
			if (c.rooted && !root) suspect( cur, n + " 속박이 남음", buffs( c ) ); if (c == h && c.flying != fly) suspect( cur, "영웅 부유 " + (c.flying ? "남음" : "사라짐"), buffs( c ) );
			float s = c.speed(); if (Float.isNaN( s ) || Float.isInfinite( s ) || s > 12 || s < 0.05f) suspect( cur, n + " 이동 속도 " + (s > 12 ? "지나침" : "이상"), s + buffs( c ) );
			float cd = c.cooldown(); if (Float.isNaN( cd ) || cd > 200 && !n.equals( "Sheep" )) suspect( cur, n + " 차례가 너무 멂", cd + buffs( c ) ); if (c.HP > c.HT * 3 || c.HP < 0) suspect( cur, n + " 체력 이상", c.HP + "/" + c.HT );
			if (c.shielding() > Math.max( 200, c.HT * 4 )) suspect( cur, n + " 방어막이 지나치게 쌓임", c.shielding() + "/" + c.HT + buffs( c ) ); if (c.shielding() < 0) suspect( cur, n + " 방어막 음수", "" + c.shielding() );
			if (c instanceof Mob && !(c instanceof NPC)){ boolean held = !c.buffs( AllyBuff.class ).isEmpty() || c.buff( TamerPartner.Bond.class ) != null || c.buff( TamerPartner.Minion.class ) != null || c.buff( GnollCage.Freed.class ) != null; if (held && c.alignment != Char.Alignment.ALLY) suspect( cur, n + " 아군 버프가 있는데 아군이 아님", buffs( c ) ); if (!held && c.alignment == Char.Alignment.ALLY && nature( c.getClass() ) == Char.Alignment.ENEMY && !n.matches( "Bee|Rat|Statue|ArmoredStatue|.*Champion.*" )) suspect( cur, n + " 아군으로 남음", buffs( c ) ); }
			if (c != h && !act.contains( c )) suspect( cur, "차례를 받지 못하는 몹 " + n, "" ); }
		for (Actor a : act) if (a instanceof Mob && !l.mobs.contains( a ) && ((Mob) a).isAlive()) suspect( cur, "층에 없는데 움직이는 몹 " + sname( a ), "" );
		try { float d = h.attackDelay(); if (Float.isNaN( d ) || d < 0.04f || d > 12) suspect( cur, "공격에 걸리는 시간 이상", d + buffs( h ) ); } catch (Throwable t){ bug( "공격 시간 셈", "", t ); }
		if (Dungeon.gold < 0 || Dungeon.energy < 0) suspect( cur, "금화·에너지 음수", Dungeon.gold + " " + Dungeon.energy ); if (l.locked && !Dungeon.bossLevel() && !(l instanceof VaultLevel) && Dungeon.branch < 9) suspect( cur, "보스 층도 아닌데 잠김 " + sname( l ), "" );
		for (int i = 0; i < QuickSlot.SIZE; i++){ Item q = Dungeon.quickslot.getItem( i ); if (q != null && !Dungeon.quickslot.isPlaceholder( i ) && !h.belongings.contains( q )) suspect( cur, "퀵슬롯에 없는 물건 " + sname( q ), "" ); }
		boolean stop = !h.buffs( com.shatteredpixel.shatteredpixeldungeon.plants.Swiftthistle.TimeBubble.class ).isEmpty() || h.buff( TimekeepersHourglass.timeFreeze.class ) != null; if (Math.abs( Actor.now() - now0 ) > 0.01f || stop){ now0 = Actor.now(); act0 = acts; } else if (mode.equals( "mix" ) && acts - act0 > 160) suspect( cur, "시간이 흐르지 않음 " + sname( l ), Actor.now() + buffs( h ) );
		odd = cur; }

	final HashMap<Class, Char.Alignment> natures = new HashMap<>(); Char.Alignment nature( Class c ){ if (!natures.containsKey( c )) try { natures.put( c, ((Mob) make( c )).alignment ); } catch (Throwable e){ natures.put( c, null ); } return natures.get( c ); }
	//아군으로 바꾸는 것 여럿을 한 몹에 겹침 (타락·매혹의 노래·강제 계약·빙의·광란·매혹·공포)
	void allies( Hero h ) throws Exception { ArrayList<Mob> t = new ArrayList<>(); for (Mob m : seen( h )) if (!(m instanceof NPC) && m.alignment == Char.Alignment.ENEMY && !Char.hasProp( m, Char.Property.BOSS )) t.add( m ); if (t.isEmpty()){ spawn( h, 2 ); return; } Mob m = any( t ); did( "편 겹치기" );
		for (int k = 2 + ri( 2 ); k > 0; k--){ if (!m.isAlive()) return; switch (ri( 7 )){
			case 0: if (!m.isImmune( Corruption.class ) && m.buff( Corruption.class ) == null){ note( "타락 " + sname( m ) ); AllyBuff.affectAndLoot( m, h, Corruption.class ); if (chance( 40 ) && m.buff( Corruption.class ) != null) m.buff( Corruption.class ).deep = true; } break;
			case 1: { Class e = com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfSirensSong.Enthralled.class; if (!m.isImmune( e ) && m.buff( com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfSirensSong.Enthralled.class ) == null){ note( "노래에 홀림 " + sname( m ) ); AllyBuff.affectAndLoot( m, h, com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfSirensSong.Enthralled.class ); } break; }
			case 2: if (m.alignment == Char.Alignment.ENEMY && !m.isImmune( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.ForcedPact.Pact.class )){ note( "강제 계약 " + sname( m ) ); AllyBuff.affectAndLoot( m, h, com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.ForcedPact.Pact.class ); } break;
			case 3: if (m.alignment == Char.Alignment.ENEMY && RosePossession.current() == null){ DriedRose r = h.belongings.getItem( DriedRose.class ); if (r == null){ r = new DriedRose(); if (!r.collect()) break; } DriedRose.GhostHero g = new DriedRose.GhostHero( r ); g.pos = near( h, 3 ); if (Actor.findChar( g.pos ) != null) break; GameScene.add( g ); if (RosePossession.can( g, m )){ note( "빙의 " + sname( m ) ); RosePossession.enter( g, m, 6 + ri( 8 ) ); } else { g.destroy(); if (g.sprite != null) g.sprite.killAndErase(); Dungeon.level.mobs.remove( g ); } } break;
			case 4: if (!m.isImmune( Amok.class )){ note( "광란 " + sname( m ) ); Buff.affect( m, Amok.class, 5f ); } break;
			case 5: if (!m.isImmune( Charm.class )){ note( "매혹 " + sname( m ) ); Buff.affect( m, Charm.class, 5f ).object = h.id(); } break;
			case 6: if (!m.isImmune( Terror.class )){ note( "공포 " + sname( m ) ); Buff.affect( m, Terror.class, 5f ).object = h.id(); } break; } } }

	// ── 겹쳐 쓰기
	ArrayList<String> todo2 = new ArrayList<>(); ArrayList<Class> combo = new ArrayList<>(); final HashSet<String> pairs = new HashSet<>(); int plans = 0; String last = "";
	Item find( Hero h, Class c ){ for (Item i : bag( h )) if (i.getClass() == c) return i; return null; }
	void hold( Hero h, Class c, int q ) throws Exception { Item i = item( c ); i.identify( false ); if (i.stackable) i.quantity( q ); if (i instanceof EquipableItem && chance( 85 )) i.cursed = false; if (i instanceof Artifact && chance( 60 )) try { Field f = Artifact.class.getDeclaredField( "levelCap" ); f.setAccessible( true ); i.upgrade( Math.min( f.getInt( i ), 1 + ri( 8 ) ) ); } catch (Throwable t){ bug( "유물 강화 " + sname( i ), "", t ); } if (!i.collect()) Dungeon.level.drop( i, h.pos ).sprite.drop(); }
	@SuppressWarnings("unchecked") void plan( Hero h ) throws Exception {
		plans++; todo2.clear(); combo.clear(); clean( h ); for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (!(m instanceof NPC) && Dungeon.level.mobs.size() > 5 && m.alignment != Char.Alignment.ALLY){ if (m.sprite != null) m.sprite.killAndErase(); m.destroy(); Dungeon.level.mobs.remove( m ); }
		if (plans % 5 == 0) for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (!(m instanceof NPC)){ if (m.sprite != null) m.sprite.killAndErase(); m.destroy(); Dungeon.level.mobs.remove( m ); }
		int k = chance( 45 ) ? 3 : 2; for (int i = 0; i < k; i++) combo.add( pickItem( i == 0 ? 75 : 50 ) ); if (chance( 25 )) combo.add( any( Arrays.asList( new Class[]{ TimekeepersHourglass.class, ClockworkExoskeleton.class, CloakOfShadows.class, com.shatteredpixel.shatteredpixeldungeon.plants.Swiftthistle.Seed.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfLevitation.class, com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRecharging.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHaste.class, com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfInvisibility.class, com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation.class, com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMirrorImage.class, com.shatteredpixel.shatteredpixeldungeon.items.spells.PhaseShift.class, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.Viscosity.class } ) ) );
		for (Iterator<Class> q = combo.iterator(); q.hasNext(); ) if (!Item.class.isAssignableFrom( q.next() )) q.remove(); StringBuilder b = new StringBuilder(); for (Class c : combo){ b.append( " " ).append( c.getSimpleName() ); hold( h, c, 6 ); }
		note( "══ 겹침" + b ); for (int i = 0; i < combo.size(); i++) for (int j = i + 1; j < combo.size(); j++){ String x = combo.get( i ).getName(), y = combo.get( j ).getName(); pairs.add( x.compareTo( y ) < 0 ? x + "+" + y : y + "+" + x ); }
		if (h.belongings.armor instanceof ClassArmor) ((ClassArmor) h.belongings.armor).charge = 100;
		ArrayList<String> u = new ArrayList<>(); for (int i = 0; i < combo.size(); i++){ if (EquipableItem.class.isAssignableFrom( combo.get( i ) )) todo2.add( "E" + i ); u.add( "U" + i ); } if (chance( 50 )) u.add( "S" ); if (chance( 45 )) u.add( "B" ); if (chance( 25 )) u.add( "C" ); if (chance( 25 )) u.add( "H" ); if (chance( 20 )) u.add( "A" ); Collections.shuffle( u, rnd ); todo2.add( "M" ); todo2.addAll( u );
		int n = 3 + ri( 5 ); for (int i = 0; i < n; i++) todo2.add( chance( 55 ) ? "A" : chance( 40 ) ? "R" : chance( 40 ) ? "S" : "W" ); for (int i = 0; i < combo.size(); i++) if (chance( 60 )) todo2.add( "U" + i ); if (chance( 18 )) todo2.add( "V" ); if (chance( 14 )) todo2.add( "G" ); if (chance( 30 )){ todo2.add( "Y" ); for (int i = 0; i < 10; i++) todo2.add( chance( 70 ) ? "R" : "A" ); } if (chance( 16 )) todo2.add( "K" ); if (chance( 30 )) todo2.add( "X" ); if (chance( 30 )) for (int i = 0; i < combo.size(); i++) todo2.add( "Q" + i ); todo2.add( "R" ); todo2.add( "R" ); }
	void mixStep( Hero h ) throws Exception {
		next = System.currentTimeMillis() + 12; if (todo2.isEmpty()){ plan( h ); return; } String t = todo2.remove( 0 ); last = t; char c = t.charAt( 0 ); Class k = t.length() > 1 ? combo.get( Integer.parseInt( t.substring( 1 ) ) ) : null; Item i = k == null ? null : find( h, k ); Level l = Dungeon.level;
		switch (c){
			case 'M': if (seen( h ).size() < 3) spawn( h, 3 ); for (Mob m : seen( h )) if (!(m instanceof NPC) && !(m instanceof Swarm) && !(m instanceof Bee) && m.HT < 200 && chance( 50 )) m.HP = m.HT = m.HT * 4; break;
			case 'E': if (i != null && !i.isEquipped( h ) && i.actions( h ).contains( "EQUIP" )){ note( "장착 " + sname( i ) ); i.execute( h, "EQUIP" ); } break;
			case 'U': if (i == null){ hold( h, k, 3 ); break; } if (i instanceof Artifact) try { Field f = Artifact.class.getDeclaredField( "charge" ), g = Artifact.class.getDeclaredField( "chargeCap" ); f.setAccessible( true ); g.setAccessible( true ); if (g.getInt( i ) > 0) f.setInt( i, g.getInt( i ) ); } catch (Throwable e){ } if (i instanceof Wand) ((Wand) i).curCharges = ((Wand) i).maxCharges; ArrayList<String> as = i.actions( h ); String a = i.defaultAction(); if (a == null || !as.contains( a ) || chance( 35 )){ as.remove( "DROP" ); if (as.isEmpty()) break; a = any( as ); } if (a.equals( "EQUIP" ) && i.isEquipped( h )) break; did( "겹침 쓰기" ); note( "아이템 " + sname( i ) + " +" + i.level() + " " + a ); if (a.equals( "THROW" ) && !seen( h ).isEmpty() && chance( 80 )){ set( null, Item.class, "curUser", h ); set( null, Item.class, "curItem", i ); i.cast( h, any( seen( h ) ).pos ); } else i.execute( h, a ); break;
			case 'S': if (ActionIndicator.action != null){ note( "빠른 기술 " + sname( ActionIndicator.action ) ); did( "빠른 기술" ); ActionIndicator.action.doAction(); } else hitSomething( h ); break;
			case 'B': if (h.belongings.armor instanceof ClassArmor && h.armorAbility != null){ ((ClassArmor) h.belongings.armor).charge = 100; note( "갑옷 능력 " + sname( h.armorAbility ) ); did( "갑옷 능력" ); h.belongings.armor.execute( h, "ABILITY" ); } break;
			case 'C': curse( chance( 50 ) || seen( h ).isEmpty() ? h : any( seen( h ) ) ); break;
			case 'H': try { Buff b = (Buff) make( any( Arrays.asList( BAD ) ) ); curse( h ); curse( h ); } catch (Throwable e){ } break;
			case 'A': if (seen( h ).isEmpty()) spawn( h, 2 ); else hitSomething( h ); break;
			case 'R': note( "쉼" ); h.rest( false ); break;
			case 'W': { int cell = near( h, 3 ); if (l.passable[cell] && l.getTransition( cell ) == null){ note( "걸음 " + cell ); GameScene.handleCell( cell ); } break; }
			case 'X': explore( h ); break;
			case 'Q': if (i != null && i.isEquipped( h ) && i instanceof EquipableItem){ note( "벗음 " + sname( i ) ); i.execute( h, "UNEQUIP" ); } else if (i != null){ note( "버림 " + sname( i ) ); i.execute( h, "DROP" ); } break;
			case 'Y': allies( h ); break;
			case 'K': death( h ); break;
			case 'V': save( "이어 하기" ); break;
			case 'G': { int[] D = { 3, 8, 13, 18, 23, 27 }; int d = D[ri( InvertedDungeon.on() ? 5 : 6 )]; note( "층 옮김" ); go( d, 0 ); break; } } }

	//되살리는 것 여럿을 지닌 채 쓰러져 봄: 한 번에 하나만 닳고, 살아 있어야 함
	void death( Hero h ) throws Exception {
		if (h.buff( TimeStasis.class ) != null) return; int n = 0; Ankh a = new Ankh(); if (chance( 60 )) a.bless(); if (chance( 70 )){ a.collect(); n++; } if (chance( 60 )){ new com.shatteredpixel.shatteredpixeldungeon.items.platinum.MiniAnkh().collect(); n++; } if (n == 0) return; if (!a.isBlessed()) return;
		int was = h.belongings.getAllItems( Ankh.class ).size() + h.belongings.getAllItems( com.shatteredpixel.shatteredpixeldungeon.items.platinum.MiniAnkh.class ).size(); note( "쓰러뜨림 (되살리는 것 " + was + ")" ); did( "되살아남" ); h.HP = 1; Char by = seen( h ).isEmpty() ? h : any( seen( h ) ); h.damage( h.HT * 5 + 500, by ); if (h.HP > 0 && !h.isAlive()) bug( "되살아남", "체력이 있는데 죽음", null );
		int is = h.belongings.getAllItems( Ankh.class ).size() + h.belongings.getAllItems( com.shatteredpixel.shatteredpixeldungeon.items.platinum.MiniAnkh.class ).size(); if (was - is > 1) bug( "되살아남", "한 번에 여럿이 닳음", new Diff( was + " → " + is ) ); }

	// ── 고르기: 고르게 하는 아이템 × 모든 아이템
	int pc = -1, ps = 0, pt = 0; String pa; Class pk; ArrayList<String> acts2 = new ArrayList<>(); ArrayList<Class> targets = new ArrayList<>(); Hero ph; Item aim, tool; String aimS; ArrayList<Item> had = new ArrayList<>(); int hits = 0; long pAt; int waitN = 0;
	WndBag.ItemSelector selOf( Window w ){ return w instanceof WndBag ? ((WndBag) w).getSelector() : null; }
	ArrayList<Item> own( Hero h ){ ArrayList<Item> r = new ArrayList<>(); for (Item i : h.belongings) if (i != null) r.add( i ); return r; }
	@Override void window( Window w, long now ) throws Exception { if (mode.equals( "pick" ) && ps == 1 && w instanceof WndBag){ picking( Dungeon.hero, (WndBag) w ); return; } if (mode.equals( "pick" ) && ps == 3 && w instanceof WndBag){ choose( Dungeon.hero, (WndBag) w ); return; } super.window( w, now ); }
	void pickStep( Hero h ) throws Exception {
		long now = System.currentTimeMillis(); next = now + 8; if (pc < 0){ pc = part % 12 * (items.size() / 12) + 1; }
		if (ph != h){ ph = h; ps = 0; targets.clear(); acts2.clear(); }
		if (ps == 4){ settle( h ); return; }
		if (ps == 0){ if (acts2.isEmpty()){ pk = items.get( pc++ % items.size() ); clean( h ); tool = (Item) make( pk ); tool.identify( false ); if (tool.stackable) tool.quantity( 5 ); try { if (!tool.collect()){ return; } } catch (Throwable e){ return; } for (String a : tool.actions( h )) if (!a.matches( "DROP|THROW|EQUIP|UNEQUIP" )) acts2.add( a ); if (acts2.isEmpty()){ tool.detachAll( h.belongings.backpack ); return; } } pa = acts2.remove( 0 ); if (!h.belongings.contains( tool )){ acts2.clear(); return; } ps = 1; pAt = now; note( "고르기 " + pk.getSimpleName() + " " + pa ); tool.execute( h, pa ); return; }
		if (ps == 1){ ps = 0; return; }   //고르는 창이 뜨지 않음
		if (ps == 2){ if (pt >= targets.size() || now - pAt > 45000){ ps = 0; targets.clear(); return; } Class t = targets.get( pt++ ); clean( h ); tool = (Item) make( pk ); tool.identify( false ); if (tool.stackable) tool.quantity( 3 ); tool.collect(); aim = item( t ); if (chance( 70 )) aim.identify( false ); if (aim.stackable && chance( 50 )) aim.quantity( 4 ); if (chance( 75 )) aim.cursed = false; if (!aim.collect()) return; if (aim instanceof EquipableItem && chance( 45 ) && aim.actions( h ).contains( "EQUIP" )) try { ((EquipableItem) aim).doEquip( h ); } catch (Throwable e){ bug( "장착 " + sname( aim ), "", e ); } ps = 3; waitN = 0; return; }
		if (ps == 3){ if (waitN++ == 0){ if (!h.belongings.contains( tool )){ ps = 2; return; } had = own( h ); note( "고르기 " + pk.getSimpleName() + " " + pa + " ← " + sname( aim ) + (aim.isEquipped( h ) ? "(장착)" : "") ); tool.execute( h, pa ); return; } if (waitN > 3) ps = 2; } }
	void picking( Hero h, WndBag w ) throws Exception { WndBag.ItemSelector s = w.getSelector(); if (s == null){ w.hide(); ps = 0; return; } w.hide(); targets.clear(); pt = 0; int all = 0; ArrayList<Class> om = new ArrayList<>();
		for (Class c : items){ Item i; try { i = (Item) make( c ); i.identify( false ); if (i.isUpgradable()) i.level( 2 ); } catch (Throwable e){ continue; } boolean ok = false; try { ok = s.itemSelectable( i ); if (!ok){ i.cursed = true; ok = s.itemSelectable( i ); } } catch (Throwable e){ bug( "고르기 판단 " + pk.getSimpleName(), c.getSimpleName(), e ); } if (ok){ all++; if (mod( c ) || i.unique) targets.add( c ); else om.add( c ); } }
		Collections.shuffle( targets, rnd ); Collections.shuffle( om, rnd ); if (!mod( pk )){ if (targets.size() > 90) targets = new ArrayList<>( targets.subList( 0, 90 ) ); for (int i = 0; i < 6 && i < om.size(); i++) targets.add( om.get( i ) ); } else { targets.addAll( om ); Collections.shuffle( targets, rnd ); if (targets.size() > 110) targets = new ArrayList<>( targets.subList( 0, 110 ) ); }
		if (pa.equals( "ATTACH" ) && targets.size() > 25) targets = new ArrayList<>( targets.subList( 0, 25 ) ); did( "고르는 아이템 " + pk.getSimpleName() + "." + pa ); log( "고르기 " + pk.getSimpleName() + "." + pa + " 고를 수 있는 것 " + all + " 해 볼 것 " + targets.size() ); ps = 2; pAt = System.currentTimeMillis(); next = pAt + 150; }
	void choose( Hero h, WndBag w ) throws Exception { WndBag.ItemSelector s = w.getSelector(); w.hide(); if (s == null || !h.belongings.contains( aim )){ ps = 2; return; } boolean ok; try { ok = s.itemSelectable( aim ); } catch (Throwable e){ bug( "고르기 판단 " + pk.getSimpleName(), sname( aim ), e ); ps = 2; return; } if (!ok){ ps = 2; next = System.currentTimeMillis() + 30; return; } aimS = sname( aim ) + (aim.isEquipped( h ) ? "(장착)" : ""); hits++; did( "고름" ); s.onSelect( aim ); ps = 4; waitN = 0; next = System.currentTimeMillis() + 30; }
	void settle( Hero h ) throws Exception { if (waitN++ < 2){ next = System.currentTimeMillis() + 30; return; } ps = 2; ArrayList<Item> is = own( h ); StringBuilder lost = new StringBuilder(), got = new StringBuilder(); for (Item i : had) if (i != tool && !has( is, i )){ lost.append( " " + sname( i ) ); if (i.unique && !i.stackable || i == h.belongings.weapon) { boolean same = false; for (Item q : is) if (q.getClass() == i.getClass()) same = true; if (!same) bug( "고르기", "하나뿐인 아이템이 사라짐 " + pk.getSimpleName() + "." + pa + " ← " + aimS + " : " + sname( i ), null ); } } for (Item i : is) if (!has( had, i )) got.append( " " + sname( i ) );
		if (mod( aim.getClass() ) || mod( pk )) if (lost.length() > 0 || got.length() > 0){ String k = pk.getSimpleName() + "." + pa + " ← " + aimS; if (res.add( k + lost + got )) log( "결과 " + k + " 잃음[" + lost + " ] 얻음[" + got + " ]" ); } } HashSet<String> res = new HashSet<>();
	static boolean has( List<Item> l, Item i ){ for (Item q : l) if (q == i) return true; return false; }

	// ── 솥: 재료 겹침
	int b1 = -1, b2 = 0, trip = 0, brews = 0; ArrayList<Item> proto = new ArrayList<>(); HashSet<String> loops = new HashSet<>(); boolean shops = false;
	Item ing( Class c, int q ) throws Exception { Item i = (Item) make( c ); i.identify( false ); i.cursed = false; i.cursedKnown = true; if (i.stackable) i.quantity( q ); return i; }
	void tryBrew( Class... cs ) throws Exception { ArrayList<Item> in = new ArrayList<>(); for (Class c : cs) in.add( ing( c, 9 ) ); ArrayList<Recipe> rs; String nm = ""; for (Class c : cs) nm += " " + c.getSimpleName();
		try { rs = Recipe.findRecipes( in ); } catch (Throwable e){ bug( "조합 찾기" + nm, "", e ); return; } if (rs.isEmpty()) return;
		for (Recipe r : rs) try { ArrayList<Item> x = new ArrayList<>(); for (Class c : cs) x.add( ing( c, 9 ) ); boolean usable = true; for (Item i : x) if (!Recipe.usableInRecipe( i )) usable = false; int cost = r.cost( x ); Item s = r.sampleOutput( x ); int e0 = 0, v0 = 0; for (Item i : x){ e0 += i.energyVal(); v0 += i.value(); }
			Item o = r.brew( x ); brews++; for (Item i : x) if (i.unique && !i.stackable && usable && i.quantity() <= 0 && !(i instanceof com.shatteredpixel.shatteredpixeldungeon.items.trinkets.Trinket) && !sname( r ).matches( "Synthesis|TrinketCatalyst.Recipe|SummonElemental.Recipe" )) bug( "조합", "하나뿐인 아이템이 재료가 됨 " + sname( i ) + " → " + sname( r ), null ); int e1 = 0, v1 = 0; for (Item i : x) if (i.quantity() > 0){ e1 += i.energyVal(); v1 += i.value(); } if (!usable) continue; if (o == null){ if (!sname( r ).equals( "TrinketCatalyst$Recipe" )) bug( "조합", "결과가 없음 " + sname( r ) + nm, null ); continue; } String d = o.info(); if (broken( d ) || broken( o.name() )) bug( "문구", "조합 결과 " + sname( o ) + " " + d, null );
			int used = e0 - e1 + cost, out = o.energyVal(); if (out > used && used >= 0 && out > 0) if (loops.add( sname( r ) + nm )) bug( "에너지 고리", sname( r ) + nm + " → " + sname( o ), new Diff( "든 에너지 " + used + " (솥 " + cost + ") 나온 에너지 " + out ) ); if (o.value() > (v0 - v1) * 6 + cost * 60 && o.value() > 200) if (loops.add( "g" + sname( r ) + nm )) bug( "값 고리", sname( r ) + nm + " → " + sname( o ), new Diff( "재료 값 " + (v0 - v1) + " 솥 " + cost + " 결과 값 " + o.value() ) );
		} catch (Throwable e){ bug( "조합 " + sname( r ) + nm, "", e ); } }
	void shopLoops() throws Exception { int d0 = Dungeon.depth, br = Dungeon.branch; for (int d : new int[]{ 1, 6, 11, 16, 21 }) for (int t = 0; t < 3; t++){ Level keep = Dungeon.level; Dungeon.depth = d; Dungeon.branch = 9; try { Level m = new ModernLevel(); m.create(); for (Mob q : m.mobs) if (q instanceof ModernClerk){ ModernClerk c = (ModernClerk) q; for (int i = 0; i < c.size(); i++){ Item it = c.item( i ); if (it == null || c.price( i ) <= 0) continue; int p = c.price( i ), g = c.gets( i, 6 ); if (it.value() * g > p * 6) bug( "값 고리", "사서 되팔면 남음 " + sname( it ), new Diff( "층 " + d + " 값 " + p + " 되파는 값 " + it.value() + " 행사 " + c.dealTag( i ) ) ); int en = it.energyVal() * g; if (en * 12 > p * 6) if (loops.add( "e" + sname( it ) )) bug( "에너지 고리", "싸게 사서 에너지로 " + sname( it ), new Diff( "층 " + d + " 여섯 값 " + p * 6 + " 에너지 " + en ) ); } } } catch (Throwable e){ bug( "현대 도시 만들기", "", e ); } finally { Dungeon.level = keep; } } Dungeon.depth = d0; Dungeon.branch = br;
		for (WndPlatinumShop.Entry e : WndPlatinumShop.CATALOG){ Item i = (Item) make( e.cls ); if (i.value() > e.price * 10) bug( "값 고리", "플래티넘 칩으로 사서 되팔면 남음 " + sname( i ), new Diff( "칩 " + e.price + " 되파는 값 " + i.value() ) ); } }
	void brewStep( Hero h ) throws Exception { next = System.currentTimeMillis() + 2; long end = System.currentTimeMillis() + 60; if (!shops){ shops = true; try { shopLoops(); } catch (Throwable e){ log( "상점 값 보기 " + e ); }
			for (Class c : items){ Item i = (Item) make( c ); i.identify( false ); i.cursed = false; if (i.unique && !i.stackable && Shopkeeper.canSell( i )) bug( "팔기", "하나뿐인 아이템을 팔 수 있음 " + sname( i ), null ); if (i.value() < 0 || i.energyVal() < 0) bug( "팔기", "값이 음수 " + sname( i ), null ); if (i.stackable && !(i instanceof EquipableItem)) { Item j = (Item) make( c ); j.identify( false ); if (!i.isSimilar( j )) bug( "겹치기", "같은 물건끼리 겹쳐지지 않음 " + sname( i ), null ); } } }
		if (b1 < 0){ b1 = part; for (Class c : items) tryBrew( c ); log( "재료 하나 끝 " + brews ); }
		while (System.currentTimeMillis() < end){ if (b1 < items.size()){ if (b2 <= b1){ tryBrew( items.get( b1 ), items.get( b2 ) ); if (b2 != b1 && (mod( items.get( b1 ) ) || mod( items.get( b2 ) ))) tryBrew( items.get( b2 ), items.get( b1 ) ); b2++; } else { b2 = 0; b1 += parts; if (b1 >= items.size()) log( "재료 둘 끝 " + brews ); } } else { Class a = any( items ), b = chance( 40 ) ? a : any( items ), c = chance( 50 ) ? b : any( items ); tryBrew( a, b, c ); if (++trip % 100000 == 0) log( "재료 셋 " + trip + " 끓임 " + brews ); } acts++; } }

	// ── 배율 쌓기: 같은 무기(마법 없는 장검 +3)와 같은 몸으로 되돌린 뒤 하나씩 쓰고, 끝에는 듣는 것을 모두 이어 씀
	Mob dummy; int sk = -1, sp = 0; ArrayList<Class> cand = new ArrayList<>(); LinkedHashMap<String, float[]> gain = new LinkedHashMap<>(); float[] base0; String cur1; int phase = 0; boolean abil = false; Set<String> keepB; Hero sh;
	void place( Hero h ) throws Exception { if (dummy != null && dummy.isAlive() && Dungeon.level.mobs.contains( dummy ) && Dungeon.level.adjacent( dummy.pos, h.pos )){ dummy.HP = dummy.HT; return; } for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (!(m instanceof NPC)){ if (m.sprite != null) m.sprite.killAndErase(); m.destroy(); Dungeon.level.mobs.remove( m ); } dummy = new Gnoll(); dummy.HP = dummy.HT = 9000000; for (int n : PathFinder.NEIGHBOURS8) if (Dungeon.level.passable[h.pos + n] && Actor.findChar( h.pos + n ) == null){ dummy.pos = h.pos + n; dummy.state = dummy.PASSIVE; GameScene.add( dummy ); return; } explore( h ); }
	void bare( Hero h ) throws Exception { for (Buff b : h.buffs()) if (!keepB.contains( sname( b ) )) b.detach(); com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Longsword w = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Longsword(); w.level( 3 ); w.identify( false ); h.belongings.weapon = w; if (h.belongings.armor != null){ h.belongings.armor.inscribe( null ); } h.HP = h.HT; }
	float[] meas( Hero h ){ double s = 0; int N = 80; for (int i = 0; i < N; i++){ int b = dummy.HP; h.HP = h.HT; float d = Math.max( 0.02f, h.attackDelay() ); h.attack( dummy ); s += Math.min( 100000, Math.max( 0, b - dummy.HP ) ) / d; dummy.HP = dummy.HT; for (Buff q : dummy.buffs()) if (q.type == Buff.buffType.NEGATIVE) q.detach(); }
		double t = 0; for (int i = 0; i < 40; i++){ h.HP = h.HT; int b = h.HP + h.shielding(); h.damage( 40, dummy ); t += Math.max( 0, b - h.HP - h.shielding() ); if (!h.isAlive()) break; } h.HP = h.HT; double dr = 0; for (int i = 0; i < 60; i++) dr += h.drRoll(); return new float[]{ (float) (s / N), (float) (t / 40), h.defenseSkill( dummy ), (float) (dr / 60), h.speed() }; }
	String rat( float[] a, float[] b ){ return "공격 x" + r2( a[0] / Math.max( 0.01f, b[0] ) ) + " 받는 피해 x" + r2( a[1] / Math.max( 0.01f, b[1] ) ) + " 회피 x" + r2( a[2] / Math.max( 0.01f, b[2] ) ) + " 방어 " + r2( b[3] ) + "→" + r2( a[3] ) + " 이동 x" + r2( a[4] / Math.max( 0.01f, b[4] ) ); }
	boolean useOne( Hero h, Class c ) throws Exception { Item i = ing( c, 2 ); if (!i.collect()) return false; ArrayList<String> as = i.actions( h ); as.remove( "DROP" ); as.remove( "THROW" ); as.remove( "MERGE" ); if (as.isEmpty()) return false; String a = i.defaultAction() != null && as.contains( i.defaultAction() ) ? i.defaultAction() : as.get( as.size() - 1 ); note( "배율 " + c.getSimpleName() + " " + a ); i.execute( h, a ); return true; }
	void stackStep( Hero h ) throws Exception {
		next = System.currentTimeMillis() + 25; if (sh != h){ sh = h; keepB = new HashSet<>( Arrays.asList( "Regeneration", "Hunger" ) ); for (Buff b : h.buffs()) keepB.add( sname( b ) ); sk = 0; sp = 0; gain.clear(); abil = false; phase = 0; todo2.clear(); cand = new ArrayList<>(); for (Class c : items){ Item i = (Item) make( c ); if (!(i instanceof EquipableItem) && !(i instanceof Wand) && !i.unique && (mod( c ) || i instanceof com.shatteredpixel.shatteredpixeldungeon.items.potions.Potion || i instanceof com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll || i instanceof com.shatteredpixel.shatteredpixeldungeon.items.food.Food || i instanceof com.shatteredpixel.shatteredpixeldungeon.items.spells.Spell)) cand.add( c ); } Collections.shuffle( cand, rnd ); ArrayList<Class> keen = new ArrayList<>(); int more = 0; for (Class c : cand) if (c.getName().matches( ".*\\.(platinum|gacha)\\..*|.*(Tonic|Talisman|EnergyDrink|PhantomMeat|PeanutBread|GrilledRicecake|SoboroBread|Pineapple|PajeonKit|SoyMilk|MixedNuts|PotionOfEarthenArmor|PotionOfHaste|PotionOfStamina|ElixirOfArcaneArmor|PizzaBread|Truffles|BeefJerky|JackpotCocktail|AdrenalineSurge|FrozenCarpaccio|ScrollOfChallenge|GalbiKit|SteakKit|WildEnergy|FeatherFall|Oil|Bandage|DuctTape|Movie.*|Popcorn)" )) keen.add( c ); else if (more < 14){ more++; keen.add( c ); } cand = keen; }
		place( h ); if (dummy == null || !Dungeon.level.adjacent( dummy.pos, h.pos )) return; String who = h.heroClass + (h.another ? "(어나더)" : "") + "/" + h.subClass;
		if (phase > 0){ all( h, who ); return; }
		if (sp == 0){ clean( h ); bare( h ); place( h ); base0 = meas( h ); bare( h ); if (!abil && h.armorAbility != null && h.belongings.armor instanceof ClassArmor){ abil = true; cur1 = "갑옷 " + sname( h.armorAbility ); ((ClassArmor) h.belongings.armor).charge = 100; h.belongings.armor.execute( h, "ABILITY" ); } else { if (sk >= cand.size()){ phase = 1; return; } Class c = cand.get( sk++ ); cur1 = c.getSimpleName(); if (!useOne( h, c )) return; } sp = 1; return; }
		sp = 0; float[] o = meas( h ); boolean up = o[0] > base0[0] * 1.25f || o[1] < base0[1] * 0.8f || o[2] > base0[2] * 1.25f || o[3] > base0[3] * 1.4f + 1 || o[4] > base0[4] * 1.25f; if (up){ gain.put( cur1, o ); log( "배율 " + who + " " + cur1 + " " + rat( o, base0 ) + " 버프" + extraB( h ) ); } }
	String extraB( Hero h ){ StringBuilder b = new StringBuilder(); for (Buff q : h.buffs()) if (!keepB.contains( sname( q ) )) b.append( " " ).append( sname( q ) ); return b.toString(); }
	static String r2( float f ){ return "" + Math.round( f * 100 ) / 100f; }
	void all( Hero h, String who ) throws Exception { if (phase == 1){ phase = 2; clean( h ); bare( h ); base0 = meas( h ); bare( h ); log( "모두 겹치기 " + who + " " + gain.keySet() ); for (Class c : cand) if (gain.containsKey( c.getSimpleName() )) todo2.add( c.getName() ); return; } if (!todo2.isEmpty()){ useOne( h, Class.forName( todo2.remove( 0 ) ) ); return; } if (phase == 2){ phase = 3; return; } float[] o = meas( h ); log( "모두 겹침 " + who + " " + rat( o, base0 ) + " 버프" + extraB( h ) ); sh = null; newGame(); }
	@Override void fin( String why ){ if (!pairs.isEmpty()) log( "겹쳐 본 짝 " + pairs.size() + " 묶음 " + plans ); if (hits > 0) log( "골라 본 것 " + hits ); super.fin( why ); }
}
