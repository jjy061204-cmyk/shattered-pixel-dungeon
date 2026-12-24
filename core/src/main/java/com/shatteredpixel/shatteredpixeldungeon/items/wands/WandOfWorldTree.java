/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.WorldSaplingSprite;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 세계수의 마법 막대 — 재성장의 마법 막대 + 대지의 핵 (items/Synthesis)
 *  덩굴이 묶은 적을 찔러 피해를 주고, 충전을 둘 이상 쓰면 곁의 아군을 치유하는 '세계수의 새싹'이 돋음. 식물이 마르기까지의 충전량은 두 배
 */
public class WandOfWorldTree extends WandOfRegrowth {

	{
		image = ItemSpriteSheet.WAND_WORLD_TREE;
	}

	private int min( int lvl, int charges ){
		return charges * (1+lvl);
	}

	private int max( int lvl, int charges ){
		return charges * (4+2*lvl);
	}

	@Override
	public void onZap( Ballistica bolt ) {
		ArrayList<Char> caught = new ArrayList<>();
		for (int cell : cone.cells){
			Char ch = Actor.findChar( cell );
			if (EastArm.foe( curUser, ch ) && !caught.contains( ch )) caught.add( ch );
		}
		super.onZap( bolt );
		int charges = chargesPerCast(), lvl = buffedLvl();
		for (Char ch : caught){
			if (!ch.isAlive()) continue;
			ch.sprite.centerEmitter().burst( LeafParticle.GENERAL, 6 );
			ch.damage( Random.NormalIntRange( min( lvl, charges ), max( lvl, charges ) ), this );
		}
	}

	@Override
	protected Lotus sprout() {
		return chargesPerCast() >= 2 ? new Sapling() : null;
	}

	//치유가 닿도록 가까운 쪽에 돋음
	@Override
	protected boolean sproutsNear() {
		return true;
	}

	@Override
	protected int chargeLimit( int heroLvl, int wndLvl ) {
		int limit = super.chargeLimit( heroLvl, wndLvl );
		return limit > Integer.MAX_VALUE/2 ? limit : 2*limit;
	}

	@Override
	protected String mainStats() {
		int charges = chargesPerCast(), lvl = levelKnown ? buffedLvl() : 0;
		return Messages.get( this, "stats_desc", charges, min( lvl, charges ), max( lvl, charges ) );
	}

	//연꽃처럼 씨앗과 이슬을 지켜 주면서, 3턴마다 둘레의 영웅과 동료를 최대 체력의 2%만큼 치유함
	public static class Sapling extends Lotus {

		private static final int EVERY = 3;

		{
			spriteClass = WorldSaplingSprite.class;
		}

		private int turns = 0;

		@Override
		public boolean inRange( int pos ) {
			return Dungeon.level.trueDistance( this.pos, pos ) <= Math.max( 4, wandLvl );
		}

		@Override
		protected boolean act() {
			if (++turns % EVERY == 0) heal();
			return super.act();
		}

		private void heal(){
			//새싹이 여럿이어도 한 사람은 가장 먼저 돋은 새싹에게서만 치유받음
			for (Char ch : Actor.chars()){
				if (ch.alignment != Alignment.ALLY || !ch.isAlive() || ch.HP >= ch.HT || !inRange( ch.pos ) || first( ch ) != this) continue;
				int amount = Math.min( ch.HT - ch.HP, Math.max( 1, Math.round( ch.HT*0.02f ) ) );
				ch.HP += amount;
				if (ch.sprite != null && Dungeon.level.heroFOV[ch.pos]){
					ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amount ), FloatingText.HEALING );
					ch.sprite.emitter().burst( LeafParticle.GENERAL, 2 );
				}
			}
		}

		private static Sapling first( Char ch ){
			Sapling best = null;
			for (Char c : Actor.chars()){
				if (c instanceof Sapling && ((Sapling) c).inRange( ch.pos ) && (best == null || c.id() < best.id())) best = (Sapling) c;
			}
			return best;
		}

		private static final String TURNS = "turns";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( TURNS, turns );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			turns = bundle.getInt( TURNS );
		}
	}
}
