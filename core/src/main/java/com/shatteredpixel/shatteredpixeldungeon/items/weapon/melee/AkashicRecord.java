/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (이차원 도서관 · 낡은 도서관 배너)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

//아카식 레코드 (6티어 마도서, 마스터의 6성 전설 장비 · 이차원 도서관)
//모든 세계의 모든 일이 적혀 있다는 책. 이차원 도서관 가장 깊은 서가에 쇠사슬로 묶여 있던 것.
// - 맞힐 때마다 책장이 한 장씩 넘어감. 주문서를 읽으면 책장이 한 번에 가득 참
// - 책장 5장이 다 차면 다음 공격이 '낭독': 피해 2배, 3칸 안 보이는 다른 적 모두에게 그 피해의 60% + 2턴 마비(보스는 피해만)
public class AkashicRecord extends MeleeWeapon {

	public static final int PAGES = 5;
	public static final float READ_MULT = 2f;
	public static final float SPLASH = 0.6f;
	public static final int RANGE = 3;
	public static final float PARALYZE = 2f;

	private int pages = 0;

	{
		image = ItemSpriteSheet.AKASHIC_RECORD;
		hitSound = Assets.Sounds.HIT_MAGIC;
		hitSoundPitch = 0.9f;

		tier = 6;
		bones = false;
		unique = true;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		if (pages >= PAGES){
			pages = 0;
			damage = Math.round( damage * READ_MULT );
			recite( attacker, defender, Math.max( 1, Math.round( damage * SPLASH ) ) );
		} else {
			turnPage( attacker, 1 );
		}
		updateQuickslot();
		return super.proc( attacker, defender, damage );
	}

	private void turnPage( Char owner, int n ){
		int before = pages;
		pages = Math.min( PAGES, pages + n );
		if (before < PAGES && pages >= PAGES && owner.sprite != null && owner.sprite.visible){
			owner.sprite.showStatus( 0xBFF6FF, Messages.get( AkashicRecord.class, "ready" ) );
			Sample.INSTANCE.play( Assets.Sounds.READ, 0.8f, 1.2f );
		}
	}

	//낭독: 3칸 안의 보이는 다른 적 모두
	private void recite( Char owner, Char target, int dmg ){
		if (owner.sprite != null && owner.sprite.visible){
			owner.sprite.showStatus( 0xFF6AD8, Messages.get( this, "recite" ) );
			owner.sprite.centerEmitter().burst( Speck.factory( Speck.LIGHT ), 8 );
		}
		Sample.INSTANCE.play( Assets.Sounds.READ );
		Sample.INSTANCE.play( Assets.Sounds.ZAP, 1f, 0.8f );
		ArrayList<Char> hits = new ArrayList<>();
		for (Char ch : Actor.chars()){
			if (ch == owner || ch == target || !ch.isAlive() || ch.alignment == owner.alignment
					|| ch.alignment == Char.Alignment.NEUTRAL) continue;
			if (Dungeon.level.distance( owner.pos, ch.pos ) > RANGE) continue;
			if (owner instanceof Hero && !Dungeon.level.heroFOV[ch.pos]) continue;
			hits.add( ch );
		}
		for (Char ch : hits){
			if (owner.sprite != null && ch.sprite != null){
				((MagicMissile) owner.sprite.parent.recycle( MagicMissile.class )).reset( MagicMissile.MAGIC_MISSILE, owner.sprite, ch.sprite, null );
			}
			ch.damage( dmg, this );
			if (ch.isAlive() && !Char.hasProp( ch, Char.Property.BOSS ) && !Char.hasProp( ch, Char.Property.MINIBOSS )){
				Buff.prolong( ch, Paralysis.class, PARALYZE );
			}
			if (ch.sprite != null) ch.sprite.flash();
		}
		if (target.isAlive() && !Char.hasProp( target, Char.Property.BOSS ) && !Char.hasProp( target, Char.Property.MINIBOSS )){
			Buff.prolong( target, Paralysis.class, PARALYZE );
		}
	}

	//주문서를 읽으면 책장이 가득 참 (ThemeFx.onScrollRead)
	public static void onScrollRead( Hero hero ){
		//왼손에 든 것도 (서부 쌍검술)
		for (Object w : new Object[]{ hero.belongings.weapon(), hero.belongings.secondWep() }){
			if (!(w instanceof AkashicRecord)) continue;
			AkashicRecord r = (AkashicRecord) w;
			if (r.pages < PAGES){
				r.turnPage( hero, PAGES );
				r.updateQuickslot();
			}
		}
	}

	@Override
	public String status() {
		return pages + "/" + PAGES;
	}

	@Override
	public String desc() {
		return masterNote( Messages.get( this, "desc" ) ) + "\n\n" + Messages.get( this, "pages", pages, PAGES );
	}

	private static final String PAGES_KEY = "akashic_pages";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( PAGES_KEY, pages );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		pages = bundle.getInt( PAGES_KEY );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.LEGEND_GLOW;
	}
}
