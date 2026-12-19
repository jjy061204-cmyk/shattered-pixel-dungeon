/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//부착물: 전사의 인장을 근접 무기용으로 바꾼 느낌. 근접 무기 하나에 서로 다른 부착물을 3개까지 붙임.
//떼어 낼 때 무기가 +1 이상이면 강화 1을 부착물이 가져가고(무기 -1), 그 부착물을 다른 무기에 붙이면 그 무기 +1
public abstract class WeaponCharm extends Item {

	public static final String AC_ATTACH = "ATTACH";
	public static final String AC_DETACH = "DETACH_CHARM";   //무기 쪽 행동
	public static final int MAX_CHARMS = 3;

	public enum Kind {
		WHETSTONE, FEATHER, RIBBON, CHIP, BELL, KNOT, FANG;

		public Class<? extends WeaponCharm> cls(){
			switch (this){
				case WHETSTONE: return WhetstoneCharm.class;
				case FEATHER:   return FeatherCharm.class;
				case RIBBON:    return RibbonCharm.class;
				case CHIP:      return ChipCharm.class;
				case BELL:      return BellCharm.class;
				case KNOT:      return KnotCharm.class;
				default:        return FangCharm.class;
			}
		}
		public String title(){ return Messages.get( cls(), "name" ); }
		public String effect(){ return Messages.get( cls(), "effect" ); }
	}

	{
		stackable = true;
		defaultAction = AC_ATTACH;
		bones = false;
		levelKnown = true;
	}

	public abstract Kind kind();

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_ATTACH );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ) {
		if (action.equals( AC_ATTACH )) return Messages.get( WeaponCharm.class, "ac_attach" );
		return super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_ATTACH )){
			GameScene.selectItem( new WndBag.ItemSelector() {
				@Override
				public String textPrompt() {
					return Messages.get( WeaponCharm.class, "prompt" );
				}
				@Override
				public boolean itemSelectable( Item item ) {
					return item instanceof MeleeWeapon;
				}
				@Override
				public void onSelect( Item item ) {
					if (item instanceof MeleeWeapon) attach( hero, (MeleeWeapon) item );
				}
			} );
		}
	}

	private void attach( Hero hero, MeleeWeapon w ){
		if (w.charms.contains( kind().ordinal() )){
			GLog.w( Messages.get( WeaponCharm.class, "already" ) );
			return;
		}
		if (w.charms.size() >= MAX_CHARMS){
			GLog.w( Messages.get( WeaponCharm.class, "full", MAX_CHARMS ) );
			return;
		}
		boolean carried = level() > 0;
		WeaponCharm one = (WeaponCharm) detach( hero.belongings.backpack );
		if (one == null) return;
		w.charms.add( kind().ordinal() );
		if (carried) w.upgrade();
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK );
		GLog.p( Messages.get( WeaponCharm.class, carried ? "attached_up" : "attached", one.name(), w.name() ) );
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//무기에서 떼어 냄 (무기 강화 1을 가져감)
	public static void detachFrom( Hero hero, Weapon w, Kind k ){
		if (!w.charms.remove( (Integer) k.ordinal() )) return;
		WeaponCharm c = Reflection.newInstance( k.cls() );
		boolean took = false;
		if (w.level() > 0){
			w.degrade();
			c.upgrade();
			took = true;
		}
		if (!c.collect( hero.belongings.backpack )){
			Dungeon.level.drop( c, hero.pos ).sprite.drop();
		}
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK, 1f, 0.8f );
		GLog.i( Messages.get( WeaponCharm.class, took ? "detached_up" : "detached", c.name(), w.name() ) );
		hero.spendAndNext( 1f );
		Item.updateQuickslot();
	}

	@Override
	public int level() { return Math.min( 1, super.level() ); }

	@Override
	public boolean isSimilar( Item item ) {
		return super.isSimilar( item ) && item.level() == level();
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 40 * quantity; }

	@Override
	public String desc() {
		String d = Messages.get( this, "desc" ) + "\n\n" + Messages.get( WeaponCharm.class, "rules", MAX_CHARMS );
		if (level() > 0) d += "\n\n" + Messages.get( WeaponCharm.class, "carrying" );
		return d;
	}

	// ---- 효과 (무기에서 부름) ----

	private static boolean has( Weapon w, Kind k ){
		return w != null && w.charms.contains( k.ordinal() );
	}

	public static float accuracyMult( Weapon w ){
		return has( w, Kind.FEATHER ) ? 1.25f : 1f;
	}

	public static int proc( Weapon w, Char attacker, Char defender, int dmg ){
		if (w == null || w.charms.isEmpty() || !(attacker instanceof Hero)) return dmg;
		Hero hero = (Hero) attacker;
		if (has( w, Kind.WHETSTONE )) dmg = Math.round( dmg * 1.12f );
		if (has( w, Kind.RIBBON ) && defender.HP <= defender.HT * 0.3f) dmg = Math.round( dmg * 1.35f );
		if (has( w, Kind.FANG ) && defender instanceof Mob && ((Mob) defender).surprisedBy( hero, true )){
			dmg = Math.round( dmg * 1.5f );
		}
		if (has( w, Kind.CHIP ) && Random.Float() < 0.15f){
			int g = 2 + Dungeon.depth;
			Dungeon.gold += g;
			if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.NEUTRAL, Integer.toString( g ), FloatingText.GOLD );
		}
		if (has( w, Kind.BELL ) && Random.Float() < 0.15f && defender.isAlive()){
			Buff.prolong( defender, Slow.class, 2f );
		}
		if (has( w, Kind.KNOT ) && dmg >= defender.HP && hero.HP < hero.HT){
			int heal = Math.min( hero.HT - hero.HP, 2 + Dungeon.depth / 3 );
			hero.HP += heal;
			if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}
		return dmg;
	}

	//무기 설명에 붙이는 줄
	public static String info( Weapon w ){
		if (w == null || w.charms.isEmpty()) return "";
		StringBuilder sb = new StringBuilder( Messages.get( WeaponCharm.class, "info_head", w.charms.size(), MAX_CHARMS ) );
		for (int i : w.charms){
			Kind k = Kind.values()[ i ];
			sb.append( "\n_" ).append( k.title() ).append( "_: " ).append( k.effect() );
		}
		return sb.toString();
	}
}
