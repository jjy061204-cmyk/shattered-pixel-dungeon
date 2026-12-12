/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (외계 함선 · 외계 기술 배너)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

//기함 역장 갑주 '이벤트 호라이즌' (6티어 갑옷, 마스터의 6성 전설 장비 · 외계 함선)
//외계 함선의 함장이 입던 흰 합금 갑주. 가슴의 작은 검은 핵이 둘레에 역장을 두름.
// - 역장은 5턴마다 한 겹씩 차오름(최대 2겹)
// - 공격을 받으면 한 겹을 써서 그 피해를 모두 막고, 막은 피해를 공격자에게 그대로 되돌림
public class EventHorizon extends Armor {

	public static final int MAX_LAYERS = 2;
	public static final int RECHARGE = 5;

	{
		image = ItemSpriteSheet.EVENT_HORIZON;
		bones = false;
		unique = true;
	}

	public EventHorizon() {
		super( 5 );
	}

	@Override
	public int DRMax( int lvl ) {
		return Math.round( super.DRMax( lvl ) * 6f / 5f );
	}

	@Override
	public int STRReq( int lvl ) {
		return STRReq( 6, lvl );
	}

	@Override
	public void activate( Char ch ) {
		super.activate( ch );
		Buff.affect( ch, Field.class );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		Field f = defender.buff( Field.class );
		if (f != null && f.layers > 0 && damage > 0){
			f.layers--;
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0x8AE8FF, Messages.get( this, "absorb" ) );
				defender.sprite.centerEmitter().burst( Speck.factory( Speck.BLUE_LIGHT ), 8 );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.7f );
			if (attacker != null && attacker.isAlive() && attacker != defender && attacker.alignment != defender.alignment){
				attacker.damage( damage, this );
				if (attacker.sprite != null){
					attacker.sprite.flash();
					attacker.sprite.centerEmitter().burst( Speck.factory( Speck.BLUE_LIGHT ), 4 );
				}
			}
			damage = 0;
			updateQuickslot();
		}
		return damage;
	}

	private static int layers( Char ch ){
		Field f = ch == null ? null : ch.buff( Field.class );
		return f == null ? 0 : f.layers;
	}

	@Override
	public String status() {
		Hero h = com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero;
		if (h != null && h.belongings.armor() == this) return layers( h ) + "/" + MAX_LAYERS;
		return null;
	}

	@Override
	public String desc() {
		String d = super.desc();
		Hero h = com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero;
		if (h != null && h.belongings.armor() == this){
			d += "\n\n" + Messages.get( this, "gauge", layers( h ), MAX_LAYERS );
		}
		return d;
	}

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.LEGEND_GLOW;
	}

	//역장: 이 갑옷을 입고 있는 동안 5턴마다 한 겹
	public static class Field extends Buff {

		{
			revivePersists = true;
		}

		public int layers = MAX_LAYERS;
		private int count = 0;

		@Override
		public boolean act() {
			if (!(target instanceof Hero) || !(((Hero) target).belongings.armor() instanceof EventHorizon)){
				detach();
				return true;
			}
			if (layers < MAX_LAYERS && ++count >= RECHARGE){
				count = 0;
				layers++;
				((Hero) target).belongings.armor().updateQuickslot();
			}
			spend( TICK );
			return true;
		}

		private static final String LAYERS = "layers", COUNT = "count";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( LAYERS, layers );
			bundle.put( COUNT, count );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			layers = bundle.getInt( LAYERS );
			count = bundle.getInt( COUNT );
		}
	}
}
