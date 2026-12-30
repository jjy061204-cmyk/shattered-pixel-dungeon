/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 이끼 낀 반지: 황무지 도전에서 정원 방의 식물 대신 놓이는 반지. 아이템은 하나뿐이고, 끼워진 보석의 반지와 같은 힘을 냄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.rings;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Archmage;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DragonNestMobs;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blazing;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.levels.DragonRuinsLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

public class MossyRing extends Ring {

	//일반적인 반지보다 높은 단계: 평소 / 풀이나 물 타일 위
	public static final int BONUS = 1, LUSH = 2;
	public static final float FIRE = 0.125f;

	//끼워진 보석의 반지 (효과·설명은 모두 이 반지의 것을 빌림). 처음 값을 적지 말 것 — Ring()이 reset()을 먼저 부름
	private Ring gem;

	public MossyRing() {
		super();
		look();
	}

	public static MossyRing of( Class<? extends Ring> cls ){
		MossyRing r = new MossyRing();
		r.set( cls );
		return r;
	}

	//정원 방에 놓이는 것: 저주받지 않음
	public static MossyRing gift(){
		MossyRing r = new MossyRing();
		r.random();
		r.cursed = false;
		r.cursedKnown = true;
		return r;
	}

	private static Class<? extends Ring> pick(){
		return ((Ring) Generator.randomUsingDefaults( Generator.Category.RING )).getClass();
	}

	private void set( Class<? extends Ring> cls ){
		gem = Reflection.newInstance( cls );
		if (gem != null) gem.host = this;
		look();
	}

	private void look(){
		image = ItemSpriteSheet.MOSSY_RINGS[ gem == null ? 0 : gemIndex( gem.getClass() ) ];
		icon = gem == null ? -1 : gem.icon;
		buffClass = gem == null ? null : gem.buffClass;
	}

	private boolean holds( Class<? extends Ring> cls ){
		return gem != null && gem.getClass() == cls;
	}

	//보석 반지의 글과 수치를 빌리기 전에 강화 수치·저주·감정 상태를 맞춤
	private Ring gem(){
		gem.level( level() );
		gem.cursed = cursed;
		gem.cursedKnown = cursedKnown;
		gem.levelKnown = levelKnown;
		gem.anonymous = anonymous;
		return gem;
	}

	@Override
	public Class<? extends Ring> kind() { return gem == null ? null : gem.getClass(); }

	@Override
	public Ring shown() { return gem == null ? this : gem(); }

	@Override
	public void reset() {
		super.reset();
		look();
	}

	@Override
	public void anonymize() { anonymous = true; }

	@Override
	public boolean isKnown() { return gem == null || super.isKnown(); }

	@Override
	public Item random() {
		super.random();
		if (gem == null) set( pick() );
		return this;
	}

	@Override
	public boolean collect( Bag container ) {
		if (gem == null) set( pick() );   //개발자 상자
		return super.collect( container );
	}

	// ── 효과의 세기 ──

	private static boolean lush( Char ch ){
		Level l = Dungeon.level;
		if (l == null || l.map == null || ch.pos < 0 || ch.pos >= l.length()) return false;
		int t = l.map[ch.pos];
		return l.water[ch.pos] || t == Terrain.GRASS || t == Terrain.HIGH_GRASS || t == Terrain.FURROWED_GRASS;
	}

	//저주받은 반지는 이끼의 덕을 보지 못함. steady: 자리나 불에 따라 바뀌지 않는 것 (최대 체력)
	private int moss( int normal, boolean steady ){
		if (cursed) return normal;
		Char ch = buff == null ? null : buff.target;
		int b = normal + (!steady && ch != null && lush( ch ) ? LUSH : BONUS);
		return !steady && b > 0 && ch != null && ch.buff( Burning.class ) != null ? b / 2 : b;
	}

	@Override
	public int soloBonus() { return moss( super.soloBonus(), false ); }

	@Override
	public int soloBuffedBonus() { return moss( super.soloBuffedBonus(), holds( RingOfMight.class ) ); }

	@Override
	protected RingBuff buff() {
		if (gem == null) set( pick() );
		return gem.buff();
	}

	// ── 불에 약함 ──

	private static boolean isFire( Object src ){
		return src instanceof Burning || src instanceof WandOfFireblast || src instanceof Blazing || src instanceof ElementalDamage.Fire
				|| src instanceof Archmage.RawFire || src instanceof RedDragon.DragonFire || src instanceof DragonNestMobs.Wyvern.Breath
				|| src instanceof DragonRuinsLevel.LavaBurn;
	}

	//Hero.damage (소수점은 확률로 — 작은 피해도 평균 12.5%)
	public static int onHeroDamaged( Hero hero, int dmg, Object src ){
		if (dmg <= 0 || !isFire( src )) return dmg;
		int n = (hero.belongings.ring() instanceof MossyRing ? 1 : 0) + (hero.belongings.misc() instanceof MossyRing ? 1 : 0);
		if (n == 0) return dmg;
		float ex = dmg * FIRE * n;
		return dmg + (int) ex + (Random.Float() < ex - (int) ex ? 1 : 0);
	}

	// ── 장착: 힘의 반지는 최대 체력, 완력의 반지는 결투자의 자세 ──

	private void refreshHT( Hero hero ){
		if (holds( RingOfMight.class )) hero.updateHT( false );
	}

	@Override
	public void activate( Char ch ) {
		super.activate( ch );
		if (holds( RingOfForce.class ) && ch instanceof Hero && ((Hero) ch).heroClass == HeroClass.DUELIST){
			Buff.affect( ch, MeleeWeapon.Charger.class );
		}
	}

	@Override
	public boolean doEquip( Hero hero ) {
		if (!super.doEquip( hero )) return false;
		refreshHT( hero );
		return true;
	}

	@Override
	public boolean doUnequip( Hero hero, boolean collect, boolean single ) {
		if (!super.doUnequip( hero, collect, single )) return false;
		refreshHT( hero );
		RingOfForce.dropStance( hero );
		return true;
	}

	@Override
	public Item upgrade() {
		super.upgrade();
		if (buff != null && buff.target instanceof Hero) refreshHT( (Hero) buff.target );
		return this;
	}

	@Override
	public Item level( int value ) {
		super.level( value );
		if (buff != null && buff.target instanceof Hero) refreshHT( (Hero) buff.target );
		return this;
	}

	@Override
	public String defaultAction() {
		return holds( RingOfForce.class ) ? gem().defaultAction() : super.defaultAction();
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (holds( RingOfForce.class ) && hero.heroClass == HeroClass.DUELIST && isEquipped( hero )) actions.add( RingOfForce.AC_ABILITY );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ) {
		return action.equals( RingOfForce.AC_ABILITY ) && holds( RingOfForce.class ) ? gem().actionName( action, hero ) : super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ) {
		if (action.equals( RingOfForce.AC_ABILITY ) && holds( RingOfForce.class )) gem().execute( hero, action );
		else super.execute( hero, action );
	}

	// ── 글 ──

	@Override
	public String name() { return Messages.get( this, "name" ); }

	@Override
	public String desc() {
		String d = Messages.get( this, "desc" ) + "\n\n";
		if (gem == null) return d + Messages.get( this, "any" ) + "\n\n" + traits();
		String stone = Messages.get( this, "gem_" + gemName( gem.getClass() ) );
		return d + (isKnown() ? Messages.get( this, "set", stone, Messages.get( gem, "name" ) ) : Messages.get( this, "set_unknown", stone ));
	}

	private String traits(){
		return Messages.get( this, "traits", BONUS, LUSH, Messages.decimalFormat( "#.##", 100 * FIRE ) )
				+ (holds( RingOfMight.class ) && isKnown() ? " " + Messages.get( this, "steady" ) : "");
	}

	@Override
	public String info() {
		String s = super.info();
		if (gem == null) return s;
		if (holds( RingOfForce.class ) && isKnown()) s += ((RingOfForce) gem()).duelistInfo();
		return s + "\n\n" + traits();
	}

	@Override
	protected String statsInfo() { return gem == null ? "" : gem().statsInfo(); }

	//강화 창의 수치 (보석 반지가 단계에 1을 더해 셈)
	private int shift( int level ){ return cursed && cursedKnown ? level : level + BONUS; }

	@Override
	public String upgradeStat1( int level ) { return gem == null ? null : gem().upgradeStat1( shift( level ) ); }

	@Override
	public String upgradeStat2( int level ) { return gem == null ? null : gem().upgradeStat2( shift( level ) ); }

	@Override
	public String upgradeStat3( int level ) { return gem == null ? null : gem().upgradeStat3( shift( level ) ); }

	// ── 저장 ──

	private static final String GEM = "moss_gem";

	@Override
	@SuppressWarnings("unchecked")
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		if (bundle.contains( GEM )){
			Class<?> cls = bundle.getClass( GEM );
			if (cls != null && Ring.class.isAssignableFrom( cls )) set( (Class<? extends Ring>) cls );
		}
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		if (gem != null) bundle.put( GEM, gem.getClass() );
	}
}
