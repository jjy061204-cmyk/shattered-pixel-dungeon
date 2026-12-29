/*
 * Mirror Pixel Dungeon — 유물수집가의 시간군주의 모래시계 '멈춘 자리' (사용자가 고름, 12-26).
 *
 * 모래를 뿌린 3x3 타일만 시간이 멈춤(5턴). 그 안의 적은 움직이지 못하고, 받은 피해는 몸에 멈춰 있다가
 * 시간이 다시 흐르는 순간 한꺼번에 들어감. 자리에 발을 들인 적도 멈추고, 자리 밖으로 옮겨진 적은 곧바로 풀림.
 * 영웅과 아군, 보스에게는 통하지 않음.
 */
package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.StillSand;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.Scene;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;

//영웅에게 붙어 자리를 지켜봄
public class StoppedPlace extends Buff {

	public static final int TURNS = 5;
	public static final int SAND = 0xFFD27F;     //멈춘 피해의 글자 빛깔

	{
		type = buffType.POSITIVE;
	}

	private int pos = -1, left = TURNS, depth, branch;
	private StillSand sand;
	private Scene drawnOn;

	public static void scatter( Char hero, int cell ){
		StoppedPlace old = hero.buff( StoppedPlace.class );
		if (old != null) old.detach();
		StoppedPlace p = new StoppedPlace();
		p.pos = cell;
		p.left = Math.round( TURNS * com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.grace( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TimekeepersHourglass.class ) );
		p.depth = Dungeon.depth;
		p.branch = Dungeon.branch;
		p.attachTo( hero );
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) step( m );
	}

	private boolean here(){
		return Dungeon.depth == depth && Dungeon.branch == branch;
	}

	//지금 시간이 멈춰 있는 칸인지
	private static boolean covers( int cell ){
		if (Dungeon.hero == null) return false;
		StoppedPlace p = Dungeon.hero.buff( StoppedPlace.class );
		return p != null && p.here() && Dungeon.level.distance( cell, p.pos ) <= 1;
	}

	private static boolean stoppable( Char ch ){
		return ch instanceof Mob && ch.isAlive() && ch.alignment == Char.Alignment.ENEMY
				&& !Char.hasProp( ch, Char.Property.BOSS ) && !Char.hasProp( ch, Char.Property.MINIBOSS );
	}

	//누군가 칸에 들어섬 (Level.occupyCell)
	public static void step( Char ch ){
		if (!(ch instanceof Mob) || !stoppable( ch ) || !covers( ch.pos ) || ch.buff( Held.class ) != null) return;
		Buff.affect( ch, Held.class );
	}

	//멈춘 적이 받은 피해를 맡아 둠. 돌려줌: 지금은 들어가지 않는 만큼 (Char.damage)
	public static int hold( Char ch, int dmg ){
		if (dmg <= 0 || !(ch instanceof Mob)) return 0;
		Held h = ch.buff( Held.class );
		if (h == null) return 0;
		h.stored += dmg;
		return dmg;
	}

	@Override
	public boolean act(){
		if (--left <= 0 || !here()){
			detach();
			return true;
		}
		spend( TICK );
		return true;
	}

	@Override
	public void detach(){
		super.detach();
		if (!here()) return;
		boolean any = false;
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			Held h = m.buff( Held.class );
			if (h != null){
				any = true;
				h.detach();
			}
		}
		if (any) Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 1.5f );
	}

	@Override
	public void fx( boolean on ){
		if (!on){
			if (sand != null) sand.flow();
			sand = null;
			return;
		}
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call(){
				if (target == null || target.buff( StoppedPlace.class ) != StoppedPlace.this || !here() || !(ShatteredPixelDungeon.scene() instanceof GameScene)) return;
				if (sand != null && sand.parent != null && drawnOn == Game.scene()) return;
				drawnOn = Game.scene();
				sand = new StillSand( pos );
			}
		} );
	}

	@Override
	public int icon(){ return BuffIndicator.TIME; }

	@Override
	public void tintIcon( Image icon ){ icon.hardlight( 1.3f, 1f, 0.45f ); }

	@Override
	public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }

	@Override
	public String iconTextDisplay(){ return Integer.toString( left ); }

	@Override
	public String desc(){ return Messages.get( this, "desc", left ); }

	private static final String POS = "pos", LEFT = "left", DEPTH = "depth", BRANCH = "branch";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( POS, pos );
		bundle.put( LEFT, left );
		bundle.put( DEPTH, depth );
		bundle.put( BRANCH, branch );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		pos = bundle.getInt( POS );
		left = bundle.getInt( LEFT );
		depth = bundle.getInt( DEPTH );
		branch = bundle.getInt( BRANCH );
	}

	//시간이 멈춘 적
	public static class Held extends Buff {

		{
			type = buffType.NEGATIVE;
		}

		private int stored = 0;

		public int stored(){ return stored; }

		@Override
		public boolean attachTo( Char target ){
			if (super.attachTo( target )){
				target.paralysed++;
				return true;
			}
			return false;
		}

		//자리가 사라졌거나(영웅이 층을 떠남) 밖으로 옮겨졌으면 풀림
		@Override
		public boolean act(){
			if (!covers( target.pos )){
				detach();
				return true;
			}
			spend( TICK );
			return true;
		}

		@Override
		public void detach(){
			Char ch = target;
			super.detach();
			if (ch.paralysed > 0) ch.paralysed--;
			if (stored > 0 && ch.isAlive()) pay( ch );
		}

		//멈춰 있던 피해가 한꺼번에 들어감 (방어·저항은 맞을 때 이미 셈함)
		private void pay( Char ch ){
			int dmg = stored;
			stored = 0;
			ch.HP -= dmg;
			SoulShackle.onDamaged( ch, dmg );
			if (ch.sprite != null){
				ch.sprite.showStatusWithIcon( CharSprite.NEGATIVE, Integer.toString( dmg ), FloatingText.PHYS_DMG_NO_BLOCK );
				if (Dungeon.level.heroFOV[ch.pos]){
					ch.sprite.bloodBurstA( Dungeon.hero.sprite.center(), dmg );
					ch.sprite.flash();
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 1f );
				}
			}
			if (ch.HP < 0) ch.HP = 0;
			if (!ch.isAlive()) ch.die( Dungeon.hero );
		}

		@Override
		public void fx( boolean on ){
			if (on) target.sprite.add( CharSprite.State.PARALYSED );
			else if (target.paralysed <= 1) target.sprite.remove( CharSprite.State.PARALYSED );
		}

		@Override
		public int icon(){ return BuffIndicator.TIME; }

		@Override
		public void tintIcon( Image icon ){ icon.hardlight( 1.3f, 1f, 0.45f ); }

		@Override
		public String iconTextDisplay(){ return stored > 0 ? Integer.toString( stored ) : ""; }

		@Override
		public String desc(){ return Messages.get( this, "desc", stored ); }

		private static final String STORED = "stored";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( STORED, stored );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			stored = bundle.getInt( STORED );
		}
	}
}
