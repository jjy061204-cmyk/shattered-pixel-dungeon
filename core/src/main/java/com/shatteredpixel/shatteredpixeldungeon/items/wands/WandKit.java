/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 막대 장인의 세공 도구 (12-28): 기본 마법 막대를 부품으로 나누고, 부품을 짝지어 새 막대를 조립함
 *  부품은 모두 이 안에 담김. 강화 수치와 남은 충전은 자루에 깃들어 자루를 따라다님 (부품·강화는 늘거나 사라지지 않음)
 *  부품이 모두 같은 막대에서 온 것이면 원래 막대로 되돌아감
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.QuickSlot;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndWandKit;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

public class WandKit extends Item {

	public static final String AC_CRAFT = "CRAFT";
	public static final float FIND_CHANCE = 0.25f;       //부품 발굴 1점마다

	private static final int KINDS = WandPart.values().length;

	//자루는 하나하나 강화 수치와 충전을 지님: { 종류, 강화, 충전 }
	private final ArrayList<int[]> bases = new ArrayList<>();
	private final int[] ornaments = new int[KINDS], magics = new int[KINDS];

	{
		image = ItemSpriteSheet.WAND_KIT;
		defaultAction = AC_CRAFT;
		unique = true;
		bones = false;
	}

	public static boolean isWandwright( Char ch ){
		return ch instanceof Hero && ((Hero) ch).subClass == HeroSubClass.WANDWRIGHT;
	}

	//전직하는 순간: 마탄 한 벌과 무작위 막대 한 벌의 부품. 가지고 있던 막대는 모두 알아봄
	public static void grant( Hero hero ){
		for (Wand w : hero.belongings.getAllItems( Wand.class )) w.identify();
		if (hero.belongings.getItem( WandKit.class ) != null) return;
		WandKit kit = new WandKit();
		kit.addSet( WandPart.MISSILE );
		kit.addSet( WandPart.values()[ 1 + Random.Int( KINDS - 1 ) ] );
		kit.identify();
		if (kit.collect( hero.belongings.backpack )){
			for (int i = 0; i < QuickSlot.SIZE; i++){
				if (Dungeon.quickslot.getItem( i ) == null){
					Dungeon.quickslot.setSlot( i, kit );
					break;
				}
			}
		} else {
			Dungeon.level.drop( kit, hero.pos ).sprite.drop();
		}
		updateQuickslot();
	}

	private void addSet( WandPart p ){
		bases.add( new int[]{ p.ordinal(), 0, 2 } );
		if (p.hasOrnament()) ornaments[p.ordinal()]++;
		magics[p.ordinal()]++;
	}

	//실험 모드: 부품을 모두 하나 이상
	public void fill(){
		for (WandPart p : WandPart.values()) if (count( BASE, p ) == 0 || count( MAGIC, p ) == 0) addSet( p );
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		//버리면 다시 얻을 수 없으므로 버리기·던지기는 뺌
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_CRAFT );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (!action.equals( AC_CRAFT )) return;
		if (!isWandwright( hero )) GLog.i( Messages.get( this, "not_wandwright" ) );
		else GameScene.show( new WndWandKit( this ) );
	}

	// ── 부품 ──

	public static final int BASE = 0, ORN = 1, MAGIC = 2;

	public int count( int slot, WandPart p ){
		if (slot == ORN) return ornaments[p.ordinal()];
		if (slot == MAGIC) return magics[p.ordinal()];
		int n = 0;
		for (int[] b : bases) if (b[0] == p.ordinal()) n++;
		return n;
	}

	//이 종류 가운데 강화가 가장 높은 자루의 강화 수치 (없으면 -1)
	public int bestLevel( WandPart p ){
		int best = -1;
		for (int[] b : bases) if (b[0] == p.ordinal()) best = Math.max( best, b[1] );
		return best;
	}

	public int total(){
		int n = bases.size();
		for (int i = 0; i < KINDS; i++) n += ornaments[i] + magics[i];
		return n;
	}

	private int[] takeBase( WandPart p ){
		int[] best = null;
		for (int[] b : bases) if (b[0] == p.ordinal() && (best == null || b[1] > best[1])) best = b;
		bases.remove( best );
		return best;
	}

	//세공할 수 있는 막대의 부품 { 자루, 장식, 둘째 장식, 마법 } (세공할 수 없으면 null)
	public static WandPart[] parts( Wand w ){
		if (w instanceof CraftedWand){
			CraftedWand c = (CraftedWand) w;
			return new WandPart[]{ c.base, c.ornament, c.ornament2, c.magic };
		}
		WandPart p = WandPart.of( w );
		return p == null ? null : new WandPart[]{ p, p.hasOrnament() ? p : null, null, p };
	}

	public static Wand wandOf( Item i ){
		return i instanceof MagesStaff ? ((MagesStaff) i).wand() : i instanceof Wand ? (Wand) i : null;
	}

	//세공할 수 없는 까닭 (null이면 됨)
	public static String cannot( Item i ){
		Wand w = wandOf( i );
		if (w == null || parts( w ) == null) return Messages.get( WandKit.class, "not_basic" );
		if (i.cursed) return Messages.get( WandKit.class, "cursed" );
		return null;
	}

	//부품이 모두 한 막대에서 온 것이면 원래 막대, 아니면 조립한 막대
	public static Wand assemble( WandPart base, WandPart orn, WandPart orn2, WandPart magic ){
		if (base == magic && orn2 == null && orn == (base.hasOrnament() ? base : null)) return Reflection.newInstance( base.wand );
		return CraftedWand.of( base, orn, orn2, magic );
	}

	// ── 조립·교체·분해 ──

	//target: 마법 막대나 지팡이, null이면 세공 도구 속 부품으로 새로 조립. 고른 부품은 이 막대의 것이거나 담겨 있는 것이어야 함
	public Item craft( Hero hero, Item target, WandPart base, WandPart orn, WandPart orn2, WandPart magic ){
		Wand old = wandOf( target );
		WandPart[] was = old == null ? null : parts( old );
		boolean swap = was == null || was[0] != base;

		//장식과 마법은 도로 담았다가 꺼냄
		if (was != null){
			if (was[1] != null) ornaments[was[1].ordinal()]++;
			if (was[2] != null) ornaments[was[2].ordinal()]++;
			magics[was[3].ordinal()]++;
		}
		if (orn == null && orn2 != null){
			orn = orn2;
			orn2 = null;
		}
		if (orn != null) ornaments[orn.ordinal()]--;
		if (orn2 != null) ornaments[orn2.ordinal()]--;
		magics[magic.ordinal()]--;

		int lvl = target == null ? 0 : target.trueLevel(), charge = old == null ? 0 : old.curCharges;
		if (swap){
			int[] b = takeBase( base );
			if (target == null){
				lvl = b[1];
				charge = b[2];
			} else {
				//강화는 높은 쪽이 막대에 남고, 낮은 쪽은 빼낸 자루에 담김
				bases.add( new int[]{ was[0].ordinal(), Math.min( lvl, b[1] ), 0 } );
				lvl = Math.max( lvl, b[1] );
			}
		}

		Wand w = assemble( base, orn, orn2, magic );
		w.level( lvl );
		if (old != null){
			w.resinBonus = target instanceof MagesStaff ? 0 : old.resinBonus;
			w.partialCharge = old.partialCharge;
			w.updateLevel();
		}
		w.curCharges = Math.min( charge, w.maxCharges );
		w.cursed = false;
		w.cursedKnown = true;
		w.identify();

		Item made;
		if (target instanceof MagesStaff){
			((MagesStaff) target).recraft( w, lvl, charge );
			made = target;
		} else {
			int slot = -1;
			if (target != null){
				slot = Dungeon.quickslot.getSlot( target );
				target.detachAll( hero.belongings.backpack );
			}
			if (!w.collect( hero.belongings.backpack )) Dungeon.level.drop( w, hero.pos ).sprite.drop();
			else if (slot != -1) Dungeon.quickslot.setSlot( slot, w );
			made = w;
		}
		GLog.p( Messages.get( this, target == null ? "made" : "changed", made.name() ) );
		work( hero );
		return made;
	}

	public void dismantle( Hero hero, Wand w ){
		WandPart[] p = parts( w );
		if (p == null) return;
		bases.add( new int[]{ p[0].ordinal(), w.trueLevel(), w.curCharges } );
		if (p[1] != null) ornaments[p[1].ordinal()]++;
		if (p[2] != null) ornaments[p[2].ordinal()]++;
		magics[p[3].ordinal()]++;
		w.detachAll( hero.belongings.backpack );
		GLog.i( Messages.get( this, "dismantled", w.name() ) );
		work( hero );
	}

	private void work( Hero hero ){
		updateQuickslot();
		Sample.INSTANCE.play( Assets.Sounds.EVOKE );
		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.centerEmitter().burst( Speck.factory( Speck.FORGE ), 6 );
		}
		hero.busy();
		hero.spend( 1f );
	}

	//부품 발굴: 새 층에 처음 들어서면 25/50/75%로 무작위 부품 하나
	public static void onNewFloor( Hero hero ){
		if (hero == null || Random.Float() >= FIND_CHANCE * hero.pointsInTalent( Talent.PART_SCAVENGER )) return;
		WandKit kit = hero.belongings.getItem( WandKit.class );
		if (kit == null) return;
		WandPart p = Random.element( WandPart.values() );
		int slot = Random.Int( 3 );
		while (slot == ORN && !p.hasOrnament()) p = Random.element( WandPart.values() );
		if (slot == BASE) kit.bases.add( new int[]{ p.ordinal(), 0, 0 } );
		else if (slot == ORN) kit.ornaments[p.ordinal()]++;
		else kit.magics[p.ordinal()]++;
		GLog.p( Messages.get( WandKit.class, "found", partName( slot, p ) ) );
		updateQuickslot();
	}

	public static String partName( int slot, WandPart p ){
		return slot == BASE ? p.baseName() : slot == ORN ? p.ornamentName() : Messages.get( WandKit.class, "magic_part", p.magicName() );
	}

	// ── 보이는 것 ──

	@Override
	public String status() {
		return Integer.toString( total() );
	}

	@Override
	public String desc() {
		int o = 0, m = 0;
		for (int i = 0; i < KINDS; i++){
			o += ornaments[i];
			m += magics[i];
		}
		return Messages.get( this, "desc" ) + "\n\n" + Messages.get( this, "stock", bases.size(), o, m );
	}

	@Override
	public int value() { return 0; }

	private static final String BASES = "bases", ORNS = "ornaments", MAGICS = "magics";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		int[] flat = new int[bases.size()*3];
		for (int i = 0; i < flat.length; i++) flat[i] = bases.get( i/3 )[i%3];
		bundle.put( BASES, flat );
		bundle.put( ORNS, ornaments );
		bundle.put( MAGICS, magics );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		bases.clear();
		int[] flat = bundle.getIntArray( BASES );
		for (int i = 0; flat != null && i + 2 < flat.length; i += 3) bases.add( new int[]{ flat[i], flat[i+1], flat[i+2] } );
		copy( bundle.getIntArray( ORNS ), ornaments );
		copy( bundle.getIntArray( MAGICS ), magics );
	}

	private static void copy( int[] from, int[] to ){
		for (int i = 0; from != null && i < from.length && i < to.length; i++) to[i] = from[i];
	}
}
