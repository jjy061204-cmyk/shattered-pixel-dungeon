/*
 * Shattered Pixel Dungeon 모드: 사냥꾼의 세 번째 전직 '투척수'의 투척 슬롯 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.QuickSlot;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.items.Ankh;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.Stylus;
import com.shatteredpixel.shatteredpixeldungeon.items.Torch;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.*;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.*;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.exotic.*;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.Ring;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.HurledItem;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndThrowBelt;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Visual;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//투척 슬롯 세 칸. 등록한 아이템은 가방(또는 장착 칸)에 그대로 있고, Item.throwId로 슬롯과 이어짐
// - 등록할 수 있는 것: 무기(원래 투척 무기와 영혼의 활은 빼고)·갑옷·앙크·마법 막대·반지·유물·신비한 바늘·횃불
// - 등록하면 퀵슬롯에 넣을 수 있고, 퀵슬롯·가방에서 바로 쓰면 던짐 (Item.quickAction). 원래 쓰임은 아이템 창에서 그대로
// - 맞으면 활 공격력의 2배(HurledItem). 명중·거리·반지는 투척 무기 규칙 그대로. 닿은 자리에 떨어지고 닳지 않음
// - 등록하지 않은, 투척 무기가 아닌 물건은 맞은 적에게 활 피해의 절반을 더함. 물약은 종류에 맞는 속성 피해로
public class ThrowerBelt extends Buff implements ActionIndicator.Action {

	public static final String AC_BELT = "BELT";
	public static final int SLOTS = 3;
	public static final float MULT = 2f;
	public static final float EXTRA = 0.5f;

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	private int nextId = 1;
	private final int[] ids = new int[ SLOTS ];
	private final Item[] ghosts = new Item[ SLOTS ];      //손에 없을 때도 창에 보여 줄 모습 (수량 0)

	// ── 판별 ──

	public static boolean isThrower( Hero hero ){
		return hero != null && hero.subClass == HeroSubClass.THROWER;
	}

	public static ThrowerBelt of( Hero hero ){
		return isThrower( hero ) ? hero.buff( ThrowerBelt.class ) : null;
	}

	public static boolean registered( Item item ){
		if (item == null || item.throwId == 0) return false;
		ThrowerBelt b = of( Dungeon.hero );
		return b != null && b.indexOf( item.throwId ) >= 0;
	}

	public static boolean eligible( Item item ){
		if (item instanceof MissileWeapon || item instanceof SpiritBow) return false;
		return item instanceof Weapon || item instanceof Armor || item instanceof Ankh || item instanceof Wand
				|| item instanceof Ring || item instanceof Artifact || item instanceof Stylus || item instanceof Torch;
	}

	//아이템 창에 등록·해제 단추를 보일지
	public static boolean canRegister( Hero hero, Item item ){
		return of( hero ) != null && eligible( item );
	}

	private int indexOf( int id ){
		for (int i = 0; i < SLOTS; i++) if (ids[i] == id) return i;
		return -1;
	}

	// ── 슬롯 ──

	public boolean empty( int slot ){
		return ids[slot] == 0;
	}

	public int used(){
		int n = 0;
		for (int id : ids) if (id != 0) n++;
		return n;
	}

	//그 슬롯의 아이템. 지금 가지고 있지 않으면 null
	public Item item( int slot ){
		if (ids[slot] == 0 || !(target instanceof Hero)) return null;
		for (Item it : ((Hero) target).belongings) if (it.throwId == ids[slot]) return it;
		return null;
	}

	//창에 보일 모습 (손에 없으면 마지막 모습)
	public Item shown( int slot ){
		Item it = item( slot );
		return it != null ? it : ghosts[slot];
	}

	public boolean register( Item item ){
		if (!eligible( item ) || registered( item )) return false;
		for (int i = 0; i < SLOTS; i++){
			if (ids[i] != 0) continue;
			ids[i] = item.throwId = nextId++;
			ghosts[i] = item.virtual();
			GLog.p( Messages.get( this, "registered", item.name() ) );
			refreshButton();
			return true;
		}
		GLog.w( Messages.get( this, "full", SLOTS ) );
		return false;
	}

	public void unregister( int slot ){
		int id = ids[slot];
		if (id == 0) return;
		Item it = item( slot );
		ids[slot] = 0;
		ghosts[slot] = null;
		if (it != null){
			it.throwId = 0;
			//원래 퀵슬롯에 넣을 수 없는 것이면 자리에서 뺌
			if (it.defaultAction() == null) Dungeon.quickslot.clearItem( it );
		}
		for (int i = 0; i < QuickSlot.SIZE; i++){
			Item q = Dungeon.quickslot.getItem( i );
			if (q != null && q.quantity() == 0 && q.throwId == id) Dungeon.quickslot.clearSlot( i );
		}
		refreshButton();
	}

	//아이템 창의 단추
	public static void toggle( Hero hero, Item item ){
		ThrowerBelt b = of( hero );
		if (b == null) return;
		if (registered( item )){
			String name = item.name();
			b.unregister( b.indexOf( item.throwId ) );
			GLog.i( Messages.get( ThrowerBelt.class, "removed", name ) );
		} else {
			b.register( item );
		}
	}

	//횃불·바늘처럼 쌓이는 것을 다 던져 버린 뒤 같은 종류를 새로 주우면 그 슬롯을 이어 씀
	public static void onCollect( Item item ){
		if (!item.stackable || !eligible( item )) return;
		ThrowerBelt b = of( Dungeon.hero );
		if (b == null || registered( item )) return;
		for (int i = 0; i < SLOTS; i++){
			if (b.ids[i] != 0 && b.ghosts[i] != null && b.ghosts[i].getClass() == item.getClass() && b.item( i ) == null){
				item.throwId = b.ids[i];
				return;
			}
		}
	}

	// ── 던지기 ──

	//활: 가지고 있지 않아도 같은 레벨의 활로 셈
	public static SpiritBow bow(){
		SpiritBow b = Dungeon.hero == null ? null : Dungeon.hero.belongings.getItem( SpiritBow.class );
		return b != null ? b : new SpiritBow();
	}

	//묵직한 투척: 보이는 강화 수치마다 +3/6/9%
	public static float mult( Item item ){
		int p = Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( Talent.HEFTY_THROW );
		int lvl = item == null || p == 0 ? 0 : Math.max( 0, item.visiblyUpgraded() );
		return MULT * (1f + 0.03f * p * lvl);
	}

	//뭐든지 투척: 추가 피해 활의 50% → 75/100/125%
	public static float extraMult( Hero hero ){
		return EXTRA + 0.25f * hero.pointsInTalent( Talent.ANYTHING_FLIES );
	}

	public static float delay( Hero user, Item item ){
		return new HurledItem( item ).delayFactor( user );
	}

	//등록한 아이템이 닿은 자리의 적을 때림. 손으로 돌아왔으면 true, 아니면 부른 쪽에서 바닥에 떨어뜨림
	public static boolean hurl( Hero user, Item item, int cell ){
		Char enemy = Actor.findChar( cell );
		if (enemy == null || enemy == user) return false;
		boolean hit = user.shoot( enemy, new HurledItem( item ) );
		if (!hit || Random.Float() >= 0.25f * user.pointsInTalent( Talent.RETURNING_GRIP )) return false;
		if (!item.collect( user.belongings.backpack )) return false;
		if (user.sprite != null && user.sprite.parent != null){
			((MissileSprite) user.sprite.parent.recycle( MissileSprite.class )).reset( cell, user.sprite, item, null );
			Sample.INSTANCE.play( Assets.Sounds.MISS, 0.6f, 0.6f, 1.4f );
		}
		return true;
	}

	//투척 무기가 아닌 물건: 활 피해의 절반을 더함 (빗나가지 않고 갑옷에 막히지 않음). 물약은 속성 피해
	public static void extraHit( Hero user, Item item, int cell ){
		if (!isThrower( user ) || item instanceof MissileWeapon) return;
		Char enemy = Actor.findChar( cell );
		if (enemy == null || enemy == user || enemy.alignment != Char.Alignment.ENEMY || !enemy.isAlive()) return;
		float dmg = bow().damageRoll( user ) * extraMult( user );
		if (item instanceof Potion){
			ElementalDamage.hit( enemy, dmg, elementOf( (Potion) item ) );
		} else {
			enemy.damage( Math.max( 1, Math.round( dmg ) ), new Thud() );
			Sample.INSTANCE.play( Assets.Sounds.HIT, 0.8f, 1.1f );
		}
		if (enemy.sprite != null) enemy.sprite.flash();
	}

	//추가 피해의 출처 (갑옷에 막히지 않는 물리 피해 그림, Char.NO_ARMOR_PHYSICAL_SOURCES)
	public static class Thud {}

	//물약 → 속성
	public static ElementalDamage elementOf( Potion p ){
		if (p instanceof PotionOfLiquidFlame || p instanceof PotionOfDragonsBreath || p instanceof InfernalBrew
				|| p instanceof ElixirOfDragonsBlood) return new ElementalDamage.Fire();
		if (p instanceof PotionOfFrost || p instanceof PotionOfSnapFreeze || p instanceof BlizzardBrew
				|| p instanceof ElixirOfIcyTouch) return new ElementalDamage.Ice();
		if (p instanceof PotionOfParalyticGas || p instanceof PotionOfStormClouds || p instanceof ShockingBrew) return new ElementalDamage.Shock();
		if (p instanceof PotionOfToxicGas || p instanceof PotionOfCorrosiveGas || p instanceof CausticBrew
				|| p instanceof ElixirOfToxicEssence) return new ElementalDamage.Nature();
		if (p instanceof PotionOfPurity || p instanceof PotionOfCleansing || p instanceof AquaBrew
				|| p instanceof ElixirOfAquaticRejuvenation) return new ElementalDamage.Water();
		if (p instanceof PotionOfLevitation || p instanceof PotionOfHaste || p instanceof PotionOfStamina
				|| p instanceof ElixirOfFeatherFall) return new ElementalDamage.Wind();
		if (p instanceof PotionOfInvisibility || p instanceof PotionOfShroudingFog) return new ElementalDamage.Dark();
		if (p instanceof PotionOfHealing || p instanceof PotionOfShielding || p instanceof ElixirOfHoneyedHealing) return new ElementalDamage.Life();
		if (p instanceof PotionOfStrength || p instanceof ElixirOfMight || p instanceof PotionOfMastery) return new ElementalDamage.Rock();
		if (p instanceof PotionOfEarthenArmor) return new ElementalDamage.Earth();
		if (p instanceof PotionOfMindVision || p instanceof PotionOfMagicalSight) return new ElementalDamage.Crystal();
		if (p instanceof PotionOfExperience || p instanceof PotionOfDivineInspiration || p instanceof ElixirOfArcaneArmor) return new ElementalDamage.Rune();
		return new ElementalDamage.Chaos();   //불안정한 혼합물 등
	}

	// ── 버튼 ──

	public void refreshButton(){
		Item.updateQuickslot();
		if (target == Dungeon.hero && isThrower( Dungeon.hero ) && target.isAlive()){
			if (ActionIndicator.action != this) ActionIndicator.setAction( this );
			else ActionIndicator.refresh();
		} else if (ActionIndicator.action == this){
			ActionIndicator.clearAction( this );
		}
	}

	@Override
	public boolean act() {
		if (ActionIndicator.action == null) refreshButton();
		spend( TICK );
		return true;
	}

	@Override
	public void fx( boolean on ) {
		if (on) refreshButton();
	}

	@Override
	public void detach() {
		super.detach();
		ActionIndicator.clearAction( this );
	}

	@Override
	public String actionName() {
		return Messages.get( this, "action_name" );
	}

	@Override
	public int actionIcon() {
		return HeroIcon.THROW_BELT;
	}

	@Override
	public Visual secondaryVisual() {
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		txt.text( used() + "/" + SLOTS );
		txt.hardlight( used() > 0 ? 0xFFFFFF : 0x999999 );
		txt.measure();
		return txt;
	}

	@Override
	public int indicatorColor() {
		return 0x3F6B34;
	}

	@Override
	public void doAction() {
		GameScene.show( new WndThrowBelt( this ) );
	}

	// ── 저장 ──

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "next_id", nextId );
		bundle.put( "ids", ids );
		for (int i = 0; i < SLOTS; i++) if (ghosts[i] != null) bundle.put( "ghost" + i, ghosts[i] );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		nextId = Math.max( 1, bundle.getInt( "next_id" ) );
		int[] in = bundle.getIntArray( "ids" );
		for (int i = 0; i < SLOTS; i++){
			ids[i] = in != null && i < in.length ? in[i] : 0;
			ghosts[i] = bundle.contains( "ghost" + i ) ? (Item) bundle.get( "ghost" + i ) : null;
		}
	}
}
